import { atom, read, update } from 'claude-code'
import type { EngineInterface as Engine, Register } from 'claude-code'

import type { Entry } from '../types'

const P = 'chat-sections'
const RUN_PANE = 'runs'
const EDIT_PANE = 'edits'
const EDIT_TOOLS = new Set(['Edit', 'Write', 'MultiEdit', 'NotebookEdit'])
const KEEP = 300

const entries = atom({ plugin: 'chat-sections', key: 'entries' } as const, [], { shape: 'entry-2' })
const compact = atom({ plugin: 'chat-sections', key: 'isCompact' } as const, true)
const hidden = atom({ plugin: 'chat-sections', key: 'isHidden' } as const, false)

// 화면 그리기용 메모리 캐시: 도구 행을 그릴 때 저장소를 읽지 않도록 함
let isCompact = true
const seen = new Map<string, { no: number; summary: string }>()
const counter = { run: 0, edit: 0 }

const isEdit = (tool: string) => EDIT_TOOLS.has(tool)
const oneLine = (s: unknown, n = 70) => {
  const t = String(s ?? '').replace(/\s+/g, ' ').trim()
  return t.length > n ? t.slice(0, n - 1) + '…' : t
}
const lines = (s: unknown) => (typeof s === 'string' && s !== '' ? s.split('\n').length : 0)
const base = (p: unknown) => String(p ?? '').split('/').pop() ?? ''

function describe(tool: string, input: any): { summary: string; detail: string[] } {
  const i = input ?? {}
  switch (tool) {
    case 'Bash':
      return { summary: oneLine(i.description || i.command), detail: [`$ ${oneLine(i.command, 200)}`] }
    case 'Edit':
      return {
        summary: `${base(i.file_path)}  +${lines(i.new_string)} −${lines(i.old_string)}`,
        detail: [String(i.file_path ?? '')],
      }
    case 'MultiEdit': {
      const es: any[] = Array.isArray(i.edits) ? i.edits : []
      const add = es.reduce((a, x) => a + lines(x.new_string), 0)
      const del = es.reduce((a, x) => a + lines(x.old_string), 0)
      return { summary: `${base(i.file_path)}  +${add} −${del} (${es.length}곳)`, detail: [String(i.file_path ?? '')] }
    }
    case 'Write':
      return { summary: `${base(i.file_path)}  (${lines(i.content)}줄 작성)`, detail: [String(i.file_path ?? '')] }
    case 'NotebookEdit':
      return { summary: base(i.notebook_path), detail: [String(i.notebook_path ?? '')] }
    case 'Read':
      return { summary: base(i.file_path), detail: [String(i.file_path ?? '')] }
    case 'Grep':
    case 'Glob':
      return { summary: oneLine(i.pattern), detail: [String(i.path ?? '')] }
    case 'Agent':
      return { summary: oneLine(i.description), detail: [] }
    default:
      return { summary: oneLine(JSON.stringify(i)), detail: [] }
  }
}

// 수정 항목 하나가 품는 diff 본문 줄 수의 상한 (@@ 머리말은 제외)
const PATCH_MAX_LINES = 80
// Code.source 는 탭·줄바꿈만 제어문자로 받는다: 그 밖의 문자가 하나라도 있으면 패널 트리 전체가 거부됨
const CONTROL_CHARS = /[\x00-\x08\x0b-\x1f\x7f]/g
const stripControls = (s: string) => s.replace(CONTROL_CHARS, '')
const toCount = (v: unknown) => (typeof v === 'number' && Number.isFinite(v) ? v : 0)
const hunkHeader = (oldStart: number, oldLines: number, newStart: number, newLines: number) =>
  `@@ -${oldStart},${oldLines} +${newStart},${newLines} @@`

// 도구 결과의 structuredPatch 를 화면에 그릴 unified diff 로 바꾼다 (없을 수 있음)
function toPatch(result: unknown): { patch?: string; droppedLines: number } {
  const hunks = (result as { structuredPatch?: unknown } | null | undefined)?.structuredPatch
  if (!Array.isArray(hunks)) return { droppedLines: 0 }
  const out: string[] = []
  let room = PATCH_MAX_LINES
  let droppedLines = 0
  for (const h of hunks) {
    const all: string[] = Array.isArray(h?.lines) ? h.lines.map((l: unknown) => stripControls(String(l))) : []
    if (all.length === 0) continue
    const kept = room > 0 ? all.slice(0, room) : []
    droppedLines += all.length - kept.length
    room -= kept.length
    if (kept.length === 0) continue
    // 헝크 중간에서 잘렸으면 남긴 줄로 줄 수를 다시 세어, 그래도 diff 로 읽히게 한다
    const isCut = kept.length < all.length
    let oldCount = isCut ? 0 : toCount(h.oldLines)
    let newCount = isCut ? 0 : toCount(h.newLines)
    if (isCut) {
      for (const l of kept) {
        if (l.startsWith('\\')) continue
        if (l.startsWith('+')) newCount += 1
        else if (l.startsWith('-')) oldCount += 1
        else {
          oldCount += 1
          newCount += 1
        }
      }
    }
    out.push(hunkHeader(toCount(h.oldStart), oldCount, toCount(h.newStart), newCount), ...kept)
  }
  return out.length === 0 ? { droppedLines } : { patch: out.join('\n'), droppedLines }
}

// 최근 diff 가 패널을 차지해도 위에 남겨 둘 지난 기록의 줄 수
const HISTORY_ROWS = 6

const TITLES = { [RUN_PANE]: '⚙ 실행 과정', [EDIT_PANE]: '✎ 코드 수정' } as const

async function openPanes($: Engine) {
  await $.ui.open({ id: RUN_PANE, title: TITLES[RUN_PANE] })
  await $.ui.open({ id: EDIT_PANE, title: TITLES[EDIT_PANE] })
}

async function closePanes($: Engine) {
  await $.ui.close({ id: RUN_PANE })
  await $.ui.close({ id: EDIT_PANE })
}

// 패널을 열고 키보드 포커스를 그 패널로 옮김 (Esc 로 입력창 복귀)
async function focusPane($: Engine, id: keyof typeof TITLES) {
  await openPanes($)
  const opened = await $.ui.open({ id, title: TITLES[id], focus: true })
  return opened.isPlaced
    ? `${TITLES[id]} 패널로 이동했습니다. Esc 로 입력창에 돌아옵니다.`
    : `${TITLES[id]} 패널을 아직 그리지 못했습니다: ${opened.reason}`
}

const USAGE = '/sections [show | hide | run | edit | on | off]'

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    // 다시 불러올 때 메모리 캐시를 저장된 값으로 복원
    isCompact = await read($, compact)
    for (const x of await read($, entries)) {
      seen.set(x.id, { no: x.no, summary: x.summary })
      counter[x.kind] = Math.max(counter[x.kind], x.no)
    }
    await $.command.register({
      name: 'sections',
      description:
        '실행 과정·코드 수정 패널 (show: 열기, hide: 닫고 자동으로 열지 않음, run/edit: 그 패널로 이동, on/off: 대화창 도구 출력 접기/표시)',
    })
    if (!(await read($, hidden))) void openPanes($)
    return next(e)
  })

  on('command.run', { command: 'sections' }, async ($, e) => {
    const arg = e.args.trim().toLowerCase()
    if (arg === 'off' || arg === 'on') {
      isCompact = arg === 'on'
      await update($, compact, () => isCompact)
      return { text: arg === 'on' ? '대화창에서 도구 출력을 한 줄로 접습니다.' : '대화창에 도구 출력을 원래대로 표시합니다.' }
    }
    if (arg === 'hide') {
      await update($, hidden, () => true)
      await closePanes($)
      return { text: '패널을 닫았습니다. 다음 세션에도 자동으로 열지 않습니다. 다시 보려면 /sections show' }
    }
    if (arg === 'run' || arg === 'edit') {
      await update($, hidden, () => false)
      return { text: await focusPane($, arg === 'run' ? RUN_PANE : EDIT_PANE) }
    }
    if (arg === '' || arg === 'show') {
      await update($, hidden, () => false)
      await openPanes($)
      return { text: '실행 과정 / 코드 수정 패널을 열었습니다. 패널로 이동: /sections run 또는 /sections edit' }
    }
    return { text: `알 수 없는 인자: ${arg}. 사용법: ${USAGE}` }
  })

  on('tool.call', async ($, e, next) => {
    const kind = isEdit(e.tool) ? 'edit' : 'run'
    const { summary, detail } = describe(e.tool, e)
    const no = ++counter[kind]
    seen.set(e.tool_use_id, { no, summary })
    if (seen.size > KEEP * 2) seen.delete(seen.keys().next().value!)
    const entry: Entry = {
      id: e.tool_use_id,
      kind,
      no,
      tool: e.tool,
      summary,
      detail,
      isRunning: true,
      isErrored: false,
    }
    await update($, entries, l => [...l, entry].slice(-KEEP))

    const ran = await next(e)
    const isErrored = ran.deny !== undefined || ran.isError === true
    const text = ran.deny ?? (typeof ran.text === 'string' ? ran.text : '')
    const isEditOk = isEdit(e.tool) && !isErrored
    const out = isEditOk ? [] : text.split('\n').filter(Boolean).slice(0, 8).map(l => '  ' + oneLine(l, 200))
    const { patch, droppedLines } = isEditOk ? toPatch(ran.result) : { patch: undefined, droppedLines: 0 }
    const more = droppedLines > 0 ? [`  … ${droppedLines}줄 더 있음`] : []
    await update($, entries, l =>
      l.map(x =>
        x.id === entry.id
          ? { ...x, isRunning: false, isErrored, detail: [...x.detail, ...out, ...more], ...(patch ? { patch } : {}) }
          : x,
      ),
    )
    return ran
  }).catch(($, e, next) => next(e)) // 기록이 실패해도 도구 실행은 막지 않음

  // 대화창: 도구 행을 한 줄 표시로 접음 (ctrl+o 확대 시에는 원래대로)
  on('ui.render', { component: 'ToolUse' }, ($, e, next) => {
    if (e.props.isExpanded || !isCompact) return next(e)
    const { Text } = $.ui.resolve(e)
    const edit = isEdit(e.props.tool)
    const hit = seen.get(e.props.tool_use_id)
    const mark = e.props.isRunning ? '…' : e.props.isErrored ? '✗' : '·'
    const label = edit ? '✎ 코드 수정' : '⚙ 실행'
    const sum = hit?.summary ?? describe(e.props.tool, e.props.input).summary
    return (
      <Text dimColor color={e.props.isErrored ? 'red' : undefined}>
        {`  ${mark} ${label} #${hit?.no ?? '?'} ${e.props.tool}: ${sum}`}
      </Text>
    )
  })

  on('ui.render', { component: 'ToolResult' }, ($, e, next) => {
    if (e.props.isExpanded || !isCompact) return next(e)
    const { Box } = $.ui.resolve(e)
    return <Box />
  })

  const pane = (id: string, kind: Entry['kind'], empty: string) => {
    on('ui.render', { component: 'Pane', requestId: id }, async ($, e) => {
      const { Box, Code, Text } = $.ui.resolve(e)
      const list = (await read($, entries)).filter(x => x.kind === kind)
      const room = Math.max(4, e.props.scroll?.bodyRows ?? 30)
      // diff 는 patch 를 가진 가장 최근 항목만 그린다. 자리는 diff 에 먼저 주되 지난 기록 HISTORY_ROWS 줄은 남겨,
      // 패널 맨 위에서 지난 기록과 diff 의 앞부분이 함께 보이게 한다 (나머지 diff 는 스크롤)
      const patchDrawn = [...list].reverse().find(x => x.patch !== undefined)
      const patchDrawnId = patchDrawn?.id
      const shown: Entry[] = []
      let used = Math.min(lines(patchDrawn?.patch), Math.max(0, room - HISTORY_ROWS))
      for (const x of [...list].reverse()) {
        if (used >= room) break
        shown.unshift(x)
        used += 1 + x.detail.length
      }
      return (
        <Box flexDirection="column">
          {list.length === 0 && <Text dimColor>{empty}</Text>}
          {shown.map(x => (
            <Box flexDirection="column">
              <Text bold={x.isRunning} color={x.isErrored ? 'red' : undefined}>
                {`#${x.no} ${x.isRunning ? '…' : x.isErrored ? '✗' : '✓'} ${x.tool}  ${x.summary}`}
              </Text>
              {x.detail.map(d => (
                <Text dimColor wrap="truncate-end">{`   ${d}`}</Text>
              ))}
              {x.id === patchDrawnId && x.patch !== undefined && (
                <Code source={x.patch} format="diff" path={x.detail[0]} wrap="truncate-end" />
              )}
            </Box>
          ))}
        </Box>
      )
    })
  }

  pane(RUN_PANE, 'run', '아직 실행한 작업이 없습니다.')
  pane(EDIT_PANE, 'edit', '아직 수정한 파일이 없습니다.')
}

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

async function openPanes($: Engine) {
  await $.ui.open({ id: RUN_PANE, title: '⚙ 실행 과정' })
  await $.ui.open({ id: EDIT_PANE, title: '✎ 코드 수정' })
}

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
      description: '실행 과정·코드 수정 패널 열기 (/sections off: 대화창에 도구 출력 다시 표시, on: 숨김)',
    })
    void openPanes($)
    return next(e)
  })

  on('command.run', { command: 'sections' }, async ($, e) => {
    const arg = e.args.trim().toLowerCase()
    if (arg === 'off' || arg === 'on') {
      isCompact = arg === 'on'
      await update($, compact, () => isCompact)
      return { text: arg === 'on' ? '대화창에서 도구 출력을 한 줄로 접습니다.' : '대화창에 도구 출력을 원래대로 표시합니다.' }
    }
    await openPanes($)
    return { text: '실행 과정 / 코드 수정 패널을 열었습니다. ctrl+x 로 탭 전환, Esc 로 닫기.' }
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
    const out = isEdit(e.tool) && !isErrored ? [] : text.split('\n').filter(Boolean).slice(0, 8).map(l => '  ' + oneLine(l, 200))
    await update($, entries, l =>
      l.map(x => (x.id === entry.id ? { ...x, isRunning: false, isErrored, detail: [...x.detail, ...out] } : x)),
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
      const { Box, Text } = $.ui.resolve(e)
      const list = (await read($, entries)).filter(x => x.kind === kind)
      const room = Math.max(4, e.props.scroll?.bodyRows ?? 30)
      const shown: Entry[] = []
      let used = 0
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
            </Box>
          ))}
        </Box>
      )
    })
  }

  pane(RUN_PANE, 'run', '아직 실행한 작업이 없습니다.')
  pane(EDIT_PANE, 'edit', '아직 수정한 파일이 없습니다.')
}

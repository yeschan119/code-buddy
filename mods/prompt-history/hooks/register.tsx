import { atom, read, update } from 'claude-code'
import type { EngineInterface as Engine, Register } from 'claude-code'

import type { HistoryItem } from '../types'

const PANE = 'history'
const KEEP = 200

const items = atom({ plugin: 'prompt-history', key: 'items' } as const, [], { shape: 'item-1' })
const selected = atom({ plugin: 'prompt-history', key: 'selected' } as const, null)
const query = atom({ plugin: 'prompt-history', key: 'query' } as const, '')

// 입력 기록: 남색 배경 위 버튼 목록
const C = { bg: '#14213d', card: '#1f3460', edge: '#4f7cff', text: '#e8eeff', sub: '#9fb3e8', wait: '#ffd166', rerun: '#7ee0b5' }

const oneLine = (s: string, n: number) => {
  const t = s.replace(/\s+/g, ' ').trim()
  return t.length > n ? t.slice(0, n - 1) + '…' : t
}
const hhmm = (ms: number) => {
  const d = new Date(ms)
  return `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`
}

async function openPane($: Engine) {
  await $.ui.open({ id: PANE, title: '🕘 입력 기록', focus: true, backgroundColor: C.bg })
}

async function addItem($: Engine, question: string, rerunOf?: number): Promise<number> {
  const at = await $.clock.now()
  let id = 0
  await update($, items, list => {
    id = (list.at(-1)?.id ?? 0) + 1
    const item: HistoryItem = { id, question, answer: null, at, tools: 0 }
    if (rerunOf !== undefined) item.rerunOf = rerunOf
    return [...list, item].slice(-KEEP)
  })
  return id
}

export const register: Register = on => {
  // 현재 턴에서 쓴 도구 수 (모듈 변수: 다시 불러오면 0부터)
  let tools = 0

  on('session.start', async ($, e, next) => {
    await $.command.register({
      name: 'history',
      description: '이번 세션에서 입력한 질문 목록 열기 (버튼을 누르면 답변 표시)',
    })
    return next(e)
  })

  on('command.run', { command: 'history' }, async $ => {
    await update($, selected, () => null)
    await openPane($)
    const n = (await read($, items)).length
    return { text: `입력 기록 ${n}개를 열었습니다. Tab/화살표로 이동, Enter로 선택, Esc로 닫기.` }
  })

  // 직접 입력한 질문만 기록 (슬래시 명령·자동 메시지 제외)
  on('prompt.submit', async ($, e, next) => {
    const result = await next(e)
    if (e.command || e.isMeta || e.origin.kind !== 'composer' || 'drop' in result) return result
    await addItem($, e.text)
    return result
  }).catch(($, e, next) => next(e))

  on('turn.start', ($, e, next) => {
    tools = 0
    return next(e)
  })

  on('tool.call', ($, e, next) => {
    tools += 1
    return next(e)
  })

  // 턴이 끝나면 아직 답이 없는 가장 오래된 질문에 답변을 붙임
  on('turn.complete', async ($, e, next) => {
    if (e.agentId === undefined) {
      const answer = e.isAborted && !e.answer ? '(중단됨)' : e.answer
      const used = tools
      await update($, items, list => {
        const k = list.findIndex(x => x.answer === null)
        return k < 0 ? list : list.map((x, i) => (i === k ? { ...x, answer, tools: used } : x))
      })
    }
    return next(e)
  })

  on('ui.render', { component: 'Pane', requestId: PANE }, async ($, e) => {
    const { Box, Text, Button, Markdown, Input } = $.ui.resolve(e)
    const list = await read($, items)
    const sel = await read($, selected)
    const item = sel === null ? undefined : list.find(x => x.id === sel)
    const width = Math.max(20, e.props.bodyColumns - 12)

    // 이 모드가 보낸 프롬프트는 자기 prompt.submit 훅을 거치지 않으므로 여기서 직접 기록
    const rerun = async () => {
      if (!item) return
      $.ui.toast(`#${item.id} 질문을 다시 보냅니다…`)
      const sent = await $.prompt.submit({ text: item.question, asUser: true })
      if ('drop' in sent) return
      const id = await addItem($, item.question, item.id)
      await update($, selected, () => id)
    }

    if (item) {
      return (
        <Box flexDirection="column" backgroundColor={C.bg} paddingX={1}>
          <Box gap={2}>
            <Button key="back" hotkey="b" onPress={() => update($, selected, () => null)}>
              ← 목록
            </Button>
            <Button key="rerun" hotkey="r" onPress={rerun}>
              ↻ 다시 실행
            </Button>
          </Box>
          <Text bold color={C.edge}>
            {`#${item.id}  ${hhmm(item.at)}  ·  도구 ${item.tools}회${item.rerunOf ? `  ·  #${item.rerunOf} 다시 실행` : ''}`}
          </Text>
          <Text bold>Q.</Text>
          <Text>{item.question}</Text>
          <Text> </Text>
          <Text bold>A.</Text>
          {item.answer === null ? <Text dimColor>답변을 기다리는 중…</Text> : <Markdown text={item.answer || '(텍스트 답변 없음)'} />}
        </Box>
      )
    }

    const raw = await read($, query)
    const q = raw.trim().toLowerCase()
    const shown = q === '' ? list : list.filter(x => x.question.toLowerCase().includes(q) || (x.answer ?? '').toLowerCase().includes(q))

    return (
      <Box flexDirection="column" backgroundColor={C.bg} paddingX={1}>
        <Input
          key="search"
          label="검색"
          placeholder="질문·답변에서 찾기"
          value={raw}
          autoFocus
          onInput={v => update($, query, () => v)}
          onSubmit={v => update($, query, () => v)}
        />
        <Box gap={2}>
          <Text color={C.sub}>{q === '' ? `${list.length}개` : `${shown.length} / ${list.length}개`}</Text>
          {q !== '' && (
            <Button key="reset" variant="secondary" onPress={() => update($, query, () => '')}>
              검색 지우기
            </Button>
          )}
          {list.length > 0 && (
            <Button key="clear" variant="secondary" onPress={() => update($, items, () => [])}>
              기록 비우기
            </Button>
          )}
        </Box>
        {list.length === 0 && <Text color={C.sub}>아직 입력한 질문이 없습니다.</Text>}
        {list.length > 0 && shown.length === 0 && <Text color={C.sub}>검색 결과가 없습니다.</Text>}
        {[...shown].reverse().map(x => (
          <Box
            key={`b${x.id}`}
            borderStyle="round"
            borderColor={x.answer === null ? C.wait : x.rerunOf ? C.rerun : C.edge}
            backgroundColor={C.card}
            paddingX={1}
          >
            <Button key={`q${x.id}`} variant="primary" onPress={() => update($, selected, () => x.id)}>
              {`${x.answer === null ? '⏳' : x.rerunOf ? '↻' : '▶'} #${x.id} ${hhmm(x.at)}  ${oneLine(x.question, width - 4)}`}
            </Button>
          </Box>
        ))}
      </Box>
    )
  })
}

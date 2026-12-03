import { expect, test } from 'claude-code/testing'

const PANE = {
  plugin: 'prompt-history',
  component: 'Pane',
  requestId: 'history',
  surface: 'terminal',
  props: {
    title: '입력 기록',
    isFocused: true,
    bodyColumns: 60,
    placement: 'dock',
    scroll: { offset: 0, bodyRows: 30 },
    view: {},
  },
} as const

test('질문을 기록하고, 버튼을 누르면 그 답변을 보여 준다', async ($, on) => {
  on('prompt.submit', (_, e) => ({ text: e.text }))
  on('turn.complete', () => ({ text: '' }))
  on('clock.now', () => ({ value: 0 }))

  await $.prompt.submit({ text: '첫 질문', wait: false, origin: { kind: 'composer' } } as any)
  await $.turn.complete({ answer: '첫 답변', durationMs: 1, isAborted: false, turnId: 't1' } as any)
  await $.prompt.submit({ text: '/sections', command: { name: 'sections' }, wait: false, origin: { kind: 'composer' } } as any)
  await $.prompt.submit({ text: '두번째 질문', wait: false, origin: { kind: 'composer' } } as any)

  const ui = await $.ui.mount(PANE)
  expect((await ui.find({ type: 'Button', text: /첫 질문/ }))).toBeDefined()
  expect((await ui.find({ type: 'Button', text: /sections/ }))).toBeUndefined()

  await ui.press({ key: 'q1' })
  expect((await ui.find({ type: 'Markdown' }))?.text).toBe('첫 답변')

  await ui.press({ key: 'back' })
  await ui.press({ key: 'q2' })
  expect((await ui.find({ type: 'Text', text: /기다리는/ }))).toBeDefined()
  await ui.unmount()
})

test('검색하면 목록이 걸러지고, 다시 실행은 같은 질문을 보낸다', async ($, on) => {
  const sent: string[] = []
  on('prompt.submit', (_, e) => {
    sent.push(e.text)
    return { text: e.text }
  })
  on('turn.complete', () => ({ text: '' }))
  on('clock.now', () => ({ value: 0 }))
  on('ui.toast', () => ({ value: undefined }))

  await $.prompt.submit({ text: 'git 설정', wait: false, origin: { kind: 'composer' } } as any)
  await $.turn.complete({ answer: 'quotepath 끄기', durationMs: 1, isAborted: false, turnId: 't1' } as any)
  await $.prompt.submit({ text: '모드 만들기', wait: false, origin: { kind: 'composer' } } as any)

  const ui = await $.ui.mount(PANE)
  await ui.input({ key: 'search', text: 'QuotePath', kind: 'change' })
  expect(await ui.find({ type: 'Button', text: /git 설정/ })).toBeDefined()
  expect(await ui.find({ type: 'Button', text: /모드 만들기/ })).toBeUndefined()

  await ui.press({ key: 'q1' })
  await ui.press({ key: 'rerun' })
  expect(sent.at(-1)).toBe('git 설정')
  expect((await ui.find({ type: 'Text', text: /#1 다시 실행/ }))).toBeDefined()
  await ui.unmount()
})

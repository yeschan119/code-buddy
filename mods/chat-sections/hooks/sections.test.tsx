import { expect, test } from 'claude-code/testing'

// 테스트 환경에는 패널 표면이 없으므로, 열린 패널을 기억하는 가짜 표면을 둔다
function fakeSurface(on: any) {
  const open = new Map<string, { focus: boolean }>()
  on('ui.open', (_: any, e: any) => {
    open.set(e.id, { focus: e.focus === true || open.get(e.id)?.focus === true })
    return { value: { isPlaced: true } }
  })
  on('ui.close', (_: any, e: any) => {
    open.delete(e.id)
    return { value: undefined }
  })
  return {
    ids: () => [...open.keys()].sort(),
    focused: () => [...open].filter(([, v]) => v.focus).map(([k]) => k),
  }
}

test('/sections hide 는 패널을 닫고, show 는 다시 연다', async ($, on) => {
  const ui = fakeSurface(on)
  await $.command.run({ command: 'sections', args: 'show' })
  expect(ui.ids()).toEqual(['edits', 'runs'])

  const hid = await $.command.run({ command: 'sections', args: 'hide' })
  expect(String(hid.text)).toContain('다음 세션에도 자동으로 열지 않습니다')
  expect(ui.ids()).toEqual([])

  await $.command.run({ command: 'sections', args: 'show' })
  expect(ui.ids()).toEqual(['edits', 'runs'])
})

test('/sections run 은 실행 과정 패널로 포커스를 옮긴다', async ($, on) => {
  const ui = fakeSurface(on)
  const r = await $.command.run({ command: 'sections', args: 'run' })
  expect(String(r.text)).toContain('실행 과정 패널로 이동했습니다')
  expect(ui.focused()).toEqual(['runs'])
})

test('알 수 없는 인자는 사용법을 알려 준다', async $ => {
  const r = await $.command.run({ command: 'sections', args: 'foo' })
  expect(String(r.text)).toContain('사용법')
})

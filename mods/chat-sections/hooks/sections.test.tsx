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

const EDIT_PANE = {
  plugin: 'chat-sections',
  component: 'Pane',
  requestId: 'edits',
  props: {
    title: '✎ 코드 수정',
    isFocused: false,
    bodyColumns: 80,
    placement: 'dock',
    scroll: { offset: 0, bodyRows: 30 },
    view: {},
  },
} as const

test('코드 수정 패널은 수정한 코드의 diff 를 그린다', async ($, on) => {
  on('ui.open', () => ({ value: { isPlaced: true } }))
  on('tool.call', () => ({
    result: {
      filePath: '/repo/src/app.ts',
      oldString: 'const a = 1',
      newString: 'const a = 2',
      originalFile: 'const a = 1\n',
      structuredPatch: [
        { oldStart: 1, oldLines: 3, newStart: 1, newLines: 3, lines: [' before', '-const a = 1', '+const a = 2', ' after'] },
      ],
      userModified: false,
      replaceAll: false,
    },
  }))

  await $.tool.call({ tool: 'Edit', file_path: '/repo/src/app.ts', old_string: 'const a = 1', new_string: 'const a = 2' })

  for (const surface of ['terminal', 'desktop'] as const) {
    const ui = await $.ui.mount({ ...EDIT_PANE, surface })
    const code = await ui.find({ type: 'Code' })
    expect(code?.props.format).toBe('diff')
    expect(String(code?.props.source)).toContain('@@ -1,3 +1,3 @@')
    expect(String(code?.props.source)).toContain('-const a = 1')
    expect(String(code?.props.source)).toContain('+const a = 2')
    await ui.unmount()
  }
})

test('diff 의 제어문자는 걸러 내고 그린다', async ($, on) => {
  on('ui.open', () => ({ value: { isPlaced: true } }))
  on('tool.call', () => ({
    result: {
      filePath: '/repo/src/crlf.ts',
      structuredPatch: [
        {
          oldStart: 1,
          oldLines: 3,
          newStart: 1,
          newLines: 3,
          // CRLF 파일의 줄 끝 \r, 그리고 도구가 섞어 보낼 수 있는 ESC
          lines: [' before\r', '-const a = 1\r', '+const a = 2\x1b\r', ' after\r'],
        },
      ],
    },
  }))

  await $.tool.call({ tool: 'Edit', file_path: '/repo/src/crlf.ts', old_string: 'const a = 1', new_string: 'const a = 2' })

  const ui = await $.ui.mount({ ...EDIT_PANE, surface: 'terminal' })
  const code = await ui.find({ type: 'Code' })
  expect(code).toBeDefined()
  const source = String(code?.props.source)
  expect(source).not.toContain('\r')
  expect(source).not.toContain('\x1b')
  expect(source).toContain('@@ -1,3 +1,3 @@')
  expect(source).toContain('+const a = 2')
  await ui.unmount()
})

test('diff 는 patch 를 가진 가장 최근 항목만 그리고, 지난 항목은 요약으로 남는다', async ($, on) => {
  on('ui.open', () => ({ value: { isPlaced: true } }))
  const body = Array.from({ length: 200 }, (_, i) => `+line ${i + 1}`)
  on('tool.call', (_: any, e: any) => ({
    result:
      e.file_path === '/repo/src/first.ts'
        ? {
            filePath: '/repo/src/first.ts',
            structuredPatch: [
              { oldStart: 1, oldLines: 1, newStart: 1, newLines: 1, lines: ['-const first = 1', '+const first = 2'] },
            ],
          }
        : {
            filePath: '/repo/src/second.ts',
            structuredPatch: [{ oldStart: 0, oldLines: 0, newStart: 1, newLines: 200, lines: body }],
          },
  }))

  await $.tool.call({ tool: 'Edit', file_path: '/repo/src/first.ts', old_string: 'const first = 1', new_string: 'const first = 2' })
  await $.tool.call({ tool: 'Edit', file_path: '/repo/src/second.ts', old_string: 'x', new_string: body.join('\n') })

  const ui = await $.ui.mount({ ...EDIT_PANE, surface: 'desktop' })
  // 긴 diff 가 지난 항목을 패널에서 밀어내지 않는다
  expect(await ui.find({ type: 'Text', text: /first\.ts/ })).toBeDefined()
  expect(await ui.find({ type: 'Text', text: /second\.ts/ })).toBeDefined()
  const codes = await ui.findAll({ type: 'Code' })
  expect(codes).toHaveLength(1)
  expect(String(codes[0]?.props.source)).toContain('+line 1')
  expect(String(codes[0]?.props.source)).not.toContain('+const first = 2')
  await ui.unmount()
})

test('긴 diff 는 80줄에서 자르고 남은 줄 수를 알려 준다', async ($, on) => {
  on('ui.open', () => ({ value: { isPlaced: true } }))
  const body = Array.from({ length: 200 }, (_, i) => `+line ${i + 1}`)
  on('tool.call', () => ({
    result: {
      type: 'create',
      filePath: '/repo/src/big.ts',
      content: body.join('\n'),
      structuredPatch: [{ oldStart: 0, oldLines: 0, newStart: 1, newLines: 200, lines: body }],
      originalFile: null,
    },
  }))

  await $.tool.call({ tool: 'Write', file_path: '/repo/src/big.ts', content: body.join('\n') })

  const ui = await $.ui.mount({ ...EDIT_PANE, surface: 'desktop' })
  const code = await ui.find({ type: 'Code' })
  const source = String(code?.props.source).split('\n')
  expect(source[0]).toBe('@@ -0,0 +1,80 @@')
  expect(source.length).toBe(81)
  expect(source[80]).toBe('+line 80')
  expect((await ui.find({ type: 'Text', text: /줄 더 있음/ }))?.text).toContain('120줄 더 있음')
  await ui.unmount()
})

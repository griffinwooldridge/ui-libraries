"""Regression cases for scripts/audit.py. Run: python3 tests/test_audit.py"""
import json, subprocess, os, sys, shutil, tempfile
A=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'audit.py')
TMP=tempfile.mkdtemp(prefix='ui-libraries-audit-')
H='// ui-libraries: hand-built - seat map picker; checked shadcn registry, Dice UI, 21st.dev\n'
fails=0
def case(name, want, files, args=None, pkg='{"name":"x"}', comp='{"aliases":{"ui":"@/components/ui"}}', hint=None, kinds=None):
    global fails
    d=os.path.join(TMP, name.replace(' ','_').replace('/','_')); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    if pkg: open(d+'/package.json','w').write(pkg)
    if comp: open(d+'/components.json','w').write(comp)
    for f,c in files.items():
        os.makedirs(os.path.dirname(os.path.join(d,f)) or d, exist_ok=True); open(os.path.join(d,f),'w').write(c)
    r=subprocess.run([sys.executable,A,'--root',d,'--json']+(args if args is not None else list(files)[:1]),capture_output=True,text=True)
    try:
        j=json.loads(r.stdout); k=sorted({x[1] for f in j['files'] for x in f['findings']}); h=sum(1 for f in j['files'] if f['hint']); tot=j['total']
    except Exception: k,h,tot=['NOJSON'],0,-1
    ok = r.returncode==want and (hint is None or h==hint) and (kinds is None or k==kinds)
    if not ok: fails+=1
    print(('ok  ' if ok else 'FAIL'), name, f'exit={r.returncode} total={tot} kinds={k} hints={h}')
P=lambda body: {'Page.tsx': body}
# round-3 set
case('B2 quoted spread', 1, P(H+'const a = <div {...{"role":"dialog"}}/>'), kinds=['hand-rolled-widget'])
case('B2 role none then spread', 1, P(H+'const a = <div role="none" {...{role:"dialog"}}/>'))
case('B2 padded role', 1, P(H+'const a = <div role=" dialog "/>'))
case('B2 two roles', 1, P(H+'const a = <div role="menu listbox"/>'))
case('B2 aria-modal spread', 1, P(H+'const a = <div {...{"aria-modal":true}}/>'))
case('B2 click spread', 1, P('const a = <div {...{onClick:go}}/>'), kinds=['clickable-container'])
case('B2 title string clean', 0, P("const a = <div {...{title:'role: \"dialog\"'}}/>"))
case('B2 arrow fn spread', 1, P('const a = <div {...{onClick: () => { go(1, 2) }, role: "button"}}/>'))
case('B2 shorthand', 1, P('const a = <div {...{onClick}}/>'))
case('B2 plain spread clean', 0, P('const a = <div {...props} className="x"/>'))
# R1
case('R1 as const outer', 1, P(H+'const a = <div {...{ role: "dialog" } as const} />'))
case('R1 as const inner', 1, P(H+'const a = <div {...{ role: "dialog" as const }} />'))
case('R1 conditional spread', 1, P(H+'const a = <div {...(open ? {role: "dialog"} : {})} />'))
case('R1 escaped quote', 1, P(H+'const a = <div {...{ title: "Say \\"Hi", role: "dialog" }} />'))
case('R1 dynamic role clean', 0, P('const menu = true; const el = <div role={menu ? "navigation" : "region"} />'))
case('R1 aria-modal false clean', 0, P('const a = <div {...{"aria-modal": false}} />'))
# R2
case('R2 padded hidden', 1, P('const a = <input type=" hidden "/>'))
case('R2 sr-only block clean', 0, P('const a = <input type="file" className="sr-only block" />'))
case('R2 hidden md:block', 1, P('const a = <input type="file" className="hidden md:block"/>'))
case('R2 sr-only focus:not-sr-only', 1, P('const a = <input type="file" className="sr-only focus:not-sr-only"/>'))
case('B5 type ident', 1, P('const hidden = "text"; const el = <input type={hidden}/>'))
case('B5 plumbing clean', 0, P('const el = <><input type="hidden" name="a"/><input type="file" className="sr-only"/><input type={"hidden"}/></>'))
# R3 + B6
case('B6 fresh line', 1, P('const a = <div>\n  Click<button/>\n</div>\n'))
case('B6 slashes fresh line', 1, P('const a = <div>\n  USD // EUR <button/>\n</div>\n'))
case('B6 after icon', 1, P('const a = <div><Icon/>Click<button/></div>'))
case('R3 after closing tag', 1, P('const a = <div><strong>Now</strong>Click<button/></div>'))
case('R3 parens in text', 1, P('const a = <p>Choose (one) or<button/></p>'))
case('R3 slashes at start', 1, P('const a = <p>// <button/></p>'))
case('R3 two comment lines clean', 0, P('// Use <Button> here\n// instead of <button>\nexport const x = 1\n'))
case('R3 comparison then comment clean', 0, P('const active = start<now && end>now\n// use <button>\n'))
case('R3 generics comments clean', 0, P('const ref = useRef<HTMLDivElement>(null)\n// use a <button> here later\nconst x: Array<string> = []\n// and a <select>\nfunction f<T>(a: T) { return a } // <table>\nconst el = <Foo />\n// <input> note\n'))
case('R3 arrow component then comment clean', 0, P('const A = () => (\n  <div className="x"/>\n)\n\n// note: <button> lives elsewhere\nconst B = () => (\n  <section>hi</section>\n)\n// and <select> too\n'))
case('R3 self-closing same line comment clean', 0, P('const el = <Foo /> // not a <button>\n'))
case('R3 block comment clean', 0, P('/* <button> */\nconst el = <Foo>{/* <input> */}</Foo>\n'))
case('R3 jsx comment after text', 0, P('const el = <Foo>\n  hello {/* <input> */}\n</Foo>\n'))
case('R3 real button in children', 1, P('const el = (\n  <Card>\n    <p>Total</p>\n    <button onClick={go}>Go</button>\n  </Card>\n)\n'))
# B3 / B4
case('B3 two statements', 1, {'A.ts':'import type { X } from "./x"; import { Dialog } from "radix-ui"'})
case('B3 multiline type clean', 0, {'A.ts':'import type {\n DialogProps\n} from "radix-ui"\n'})
case('B3 inline type clean', 0, {'A.ts':'import { type DialogProps } from "radix-ui"'})
case('B3 no space', 1, {'A.ts':'import{\n Dialog\n} from "radix-ui"\n'})
case('B3 side effect import', 1, {'A.ts':'import "cmdk"\n'})
case('B4 multiline block', 1, P('/* ui-libraries: hand-built - picker; checked shadcn\n*/\nconst a = <button/>'))
case('B4 one-line block ok', 0, P('/* ui-libraries: hand-built - picker; checked shadcn */\nconst a = <button/>'))
case('B4 line1 ok', 0, P(H+'const a = <button/>'))
case('B4 license first', 1, P('// license\n'+H+'const a = <button/>'))
# B9 / R4
case('B9 icons only -> hint', 0, {'Dialog.tsx':'import {Cross2Icon} from "@radix-ui/react-icons"; export const D = () => <div><Cross2Icon/></div>'}, hint=1)
case('B9 real ui import no hint', 0, {'Dialog.tsx':'import {Dialog} from "@/components/ui/dialog"; export const D = () => <Dialog/>','components/ui/dialog.tsx':'export const Dialog=()=>null'}, args=['Dialog.tsx'], hint=0)
case('R4 svelte $lib no hint', 0, {'Dialog.svelte':'<script>import * as Dialog from "$lib/components/ui/dialog";</script>\n<Dialog.Root />','src/lib/components/ui/dialog/index.js':''}, args=['--vendor','src/lib/components/ui','Dialog.svelte'], comp='{"aliases":{"ui":"$lib/components/ui"}}', hint=0)
case('vue click', 1, {'A.vue':'<template><div @click="go">x</div></template>'})
case('svelte click', 1, {'A.svelte':'<div on:click={go}>x</div>'})
case('bad json', 2, P('x'), comp='{"aliases":[]}')
shutil.rmtree(TMP, ignore_errors=True)
print('FAILS', fails)
sys.exit(1 if fails else 0)

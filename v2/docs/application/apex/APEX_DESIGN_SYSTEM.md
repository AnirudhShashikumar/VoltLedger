# VoltLedger APEX design system

The product uses pale field neutrals, fir-green ink and a high-visibility chartreuse accent. The accent identifies the main task and active route. Financial warnings and success states have independent semantic colours and a text label.

| Element | Rule |
| --- | --- |
| Surfaces | Field background, raised workspace rail, and card surface. Light and dark semantic values follow the same hierarchy. |
| Type | The operating system sans-serif is loaded locally. Display scale belongs to the public hero. Operational titles use compact sizes. Money, kWh, IDs and dates use tabular figures. |
| Space | The workspace uses a compact 0.65–1.15 rem rhythm with larger editorial spacing on the public page. Controls use an 8 px radius, panels a 12 px radius. |
| Interaction | One chartreuse primary action, a bounded secondary button, visible keyboard focus, concise empty and error states, native modal focus and Escape behavior. |
| Charts | The theme controls hue and grid colors. Recharts receives numeric display points with SQL-backed table alternatives. Money remains exact in repositories and documents. |
| Motion | 160 ms interaction transitions with a reduced-motion override. Local preference is applied before render. |
| Responsiveness | The shared sidebar collapses by choice on desktop and becomes a modal navigation drawer at 850 px and below. Tables own horizontal scrolling when needed. |

Theme modes are light, dark and system. Theme and table density preferences are local display preferences. The offline preview is a real capture from the isolated QA workspace. Noto Sans is embedded in PDF outputs under its bundled SIL Open Font License.

[CSS tokens and responsive rules](../../../../v2/app/src/app/globals.css) · [Shared ledger components](../../../app/src/components/ledger.tsx)

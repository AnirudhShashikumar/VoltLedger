# APEX performance report

Measurements use the production Webpack build, Chromium headless, macOS ARM64, loopback HTTP and local MySQL. The browser harness performs one warm-up and 20 timed navigations per route until its useful heading is visible.

| Route | p95 |
| --- | ---: |
| Consumer search | 837 ms |
| Bill detail | 838 ms |
| Administrator dashboard | 868 ms |

Each result met the three-second local goal. The previous release recorded 40 ms, 825 ms and 822 ms, respectively, on separate small fixture runs. APEX adds queries and UI controls, so the local numbers are not direct load or throughput comparisons. The final development launcher returned health 200. Its public page resulted in 64 ms mobile and 32 ms desktop LCP, with 0 observed CLS in each sampled viewport. One Chromium observation per viewport is a lab spot check.

The hero uses a local WebP capture. Search debounces for 240 ms, only scans the newest authorized working set and caps results. Exports and document links use download anchors to avoid unnecessary route prefetch. No app or MySQL credentials appeared in compiled browser chunk variable scans.

[Browser navigation measurements](../evidence/apex/performance.json) · [Public web vitals](../evidence/apex/public-web-vitals.json) · [Previous measured comparison](../evidence/final/BROWSER_PERFORMANCE.json)

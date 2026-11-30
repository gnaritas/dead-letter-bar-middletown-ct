# Deploy — Dead Letter Bar (Middletown CT)

- Railway project (co-host shell): the-plain-bar 604a72a9-09eb-4169-920d-e64619651640 (env production)
- Service: 2b1dd583-edb2-4444-a209-63eda4827b94 (serviceCreate 2026-11-29; account project cap workaround per DEPLOY canon)
- Preview host: https://dead-letter-bar-middletown-ct-demo.up.railway.app (-production renamed to -demo; X-Robots-Tag noindex live)
- GH: https://github.com/gnaritas/dead-letter-bar-middletown-ct (public, main; BUILT-2026-11-29 line)
- Redeploy: railway up -d -y -s dead-letter-bar-middletown-ct from sites/dead-letter-bar-middletown-ct (multi-service shell needs -s; railway.json; ~/.railway/config.json entry present)
- Form relay: Brevo HTTP v3 over 443 (BREVO_API_KEY service var, fingerprint cffe2fd403422f54; SMTP egress dead on Railway); to: lane mailbox jarvis+websites@ via MAIL_TO (canon), from: SITE sender so owner replies thread to the site address; end-to-end proven 11-30 (POST 303→/thanks, inbox hit token DLB-RESUME-1130, no MAILERR)
- Funnel canon: OPEN only on /open pixel route; CLICK on any utm'd GET; node server.js (no req.query)
- Hours on site: Tuesday–Saturday, 5 PM till midnight
- Address on site: 544 Main St, Middletown, CT 06457
- Gates: check_facts PASS | _verify FAIL[0] warn[0] | resume-run 11-30: redeploy b8c4eb9f, 17-route live walk + HEAD green, live==local md5 parity every file, X-Robots-Tag noindex per page, map iframes EAGER live (lazy gone; contact map paints in-capture), POST /contact 303→/thanks relay-proven to lane inbox (token DLB-RESUME-1130, zero MAILERR), OPEN funnel line canonical JSON, v3 render sweep PASS 0 fails (overflow 0px both viewports) + vision montages desktop+mobile 9/9 CLEAN each
- lane.db: deploy+service rows set via sites_agency_state.py; export+verify IDENTICAL
- Staged pitch: _pitch_dead-letter-bar-middletown-ct.md + .envelope.json + .send.py at projects/websites root; send duty = seat card (wake 2026-11-30 07:30 America/New_York); nothing sent at staging



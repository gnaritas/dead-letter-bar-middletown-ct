# Deploy — Dead Letter Bar (Middletown CT)

- Railway project (co-host shell): the-plain-bar 604a72a9-09eb-4169-920d-e64619651640 (env production)
- Service: 2b1dd583-edb2-4444-a209-63eda4827b94 (serviceCreate 2026-11-29; account project cap workaround per DEPLOY canon)
- Preview host: https://dead-letter-bar-middletown-ct-demo.up.railway.app (-production renamed to -demo; X-Robots-Tag noindex live)
- GH: https://github.com/gnaritas/dead-letter-bar-middletown-ct (public, main; BUILT-2026-11-29 line)
- Redeploy: railway up -d -y from sites/dead-letter-bar-middletown-ct (railway.json; ~/.railway/config.json entry present)
- Form relay: Brevo HTTP v3 over 443 (BREVO_API_KEY service var, fingerprint cffe2fd403422f54; SMTP egress dead on Railway)
- Funnel canon: OPEN only on /open pixel route; CLICK on any utm'd GET; node server.js (no req.query)
- Hours on site: Tuesday–Saturday, 5 PM till midnight
- Address on site: 544 Main St, Middletown, CT 06457
- Gates: check_facts PASS | _verify FAIL[] warn[] | live 18-route walk green | render sweeps v1+v2 PASS (18 shots each) | vision battery: og CLEAN, flagged claims adjudicated zero survivors | h1 canon live after redeploy 675105fa
- lane.db: deploy+service rows set via sites_agency_state.py; export+verify IDENTICAL
- Staged pitch: _pitch_dead-letter-bar-middletown-ct.md + .envelope.json + .send.py at projects/websites root; send duty = seat card (wake 2026-11-30 07:30 America/New_York); nothing sent at staging



# Dependency migration pilot

Generated public test fixtures from control versions 43.0.0 and 46.0.4 are retained. The candidate wheel pins are from the prior dependency pilot; the source-manifest pin has been rebased to the current desktop source after confirming the application code is identical. Run `pilot.py verify-wheel` before testing the candidate. A functional pass is not security clearance. No dependency upgrade is admitted into application or SDK requirements by this tool.

# Workflow: social media video (vertical / square)
- **Activate:** owner of the master piece (usually `hyperframes`); `brag` for launch cuts; Herk `short-form-edit` for talking-head reels.
- **Engine:** same as the master. New production with `--format portrait` (1080×1920) or `square`.
- **Inputs:** master production or brief, platform(s), hook line (first 1 s), captions on/off.
- **Rules:** studio tokens switch to vertical safe zones automatically (text inside x 120–888, y 288–1248 px); ≤ 5 words per claim; hook in the first second; captions burned in for sound-off viewing.
- **Steps:** reuse approved scenes (copy `compositions/` from the master production) → re-time to 15–45 s → `check` must show no `outside_safe_zone` → loop steps 4–8.
- **Validate:** platform-specific check when targeting one app (`hyperframes check --safe-zone tiktok|reels|shorts`); file ≤ platform limits.

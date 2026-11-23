# ArduPilot Parameter Backups

Place your ArduPilot parameter backup files (`.param`) in this directory.

## Recommended File Naming
- `leader_s500_params.param`: Parameter backup for Leader drone (SysID 50)
- `followerL_s500_params.param`: Parameter backup for Follower L drone (SysID 52)
- `followerR_s500_params.param`: Parameter backup for Follower R drone (SysID 51)

## Key Parameters Configured in These Files
- `SYSID_THISMAV`: Unique MAVLink system identifier (Leader: 50, Follower L: 52, Follower R: 51)
- `SERIAL0_BAUD`: USB baud rate (921600)
- `SR0_POSITION`: Position stream rate (10 Hz)
- `SR0_EXTRA1`: Attitude stream rate (10 Hz)
- `PSC_POSXY_P`: Position controller P-gain
- `FRAME_CLASS`: 1 (Quad)
- `FRAME_TYPE`: 1 (X-frame)


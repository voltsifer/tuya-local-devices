> **Experimental 4P controls — 55 definitions.** [Setup and risks](CONTROLS.md). For monitoring only use the main branch.

# Tuya Local · Circuit breaker profiles

Community YAML profiles for [make-all/tuya-local](https://github.com/make-all/tuya-local) in Home Assistant. These are experimental device definitions, not a standalone integration. [Инструкция на русском](README.ru.md).

| Device | Product ID | Entities | Profile |
|---|---|---:|---|
| Tongou TO-Q-SYS-JWT · LCD | `npz3qtdolailwnw3` | 39 | [YAML](devices/tongou_to_q_sys_jwt.yaml) |
| Tongou TOQCB2L · three-phase | `zu2nvxu4wv9gruem` | 36 | [YAML](devices/tongou_toqcb2l_circuitbreaker.yaml) |
| Tuya WiFi MCB 4P · `000004jonx` | `sh45wydgedautxda` | 55 | [YAML](devices/tuya_4p_sh45wydgedautxda.yaml) |

Counts refer to definitions, including hidden and optional entities. Phase power is in **W**. Confirm the Product ID and local data points (DPs) before selecting a profile. Different brands can share the same ID.

## Installation

1. Back up Home Assistant. Download the matching raw YAML and keep a copy outside the integration folder.
2. Place the file in `/config/custom_components/tuya_local/devices/` without renaming it. Restart Home Assistant.
3. When adding a device in Tuya Local, check the profile filename in the type selector. Changing an existing device type may require removing and adding its integration entry again. Record dependencies first.
4. Verify phase readings and units against Smart Life before using them in automations. Check for duplicate entities and previous kW history.

After a HACS update, check that the YAML still exists. Restore it from your copy if missing. To revert an update to a custom profile, restore the previous YAML under the same name and restart. For a profile change, restore the corresponding configuration backup.

## Validation and limits

- **TO-Q-SYS-JWT:** offline checks only. DP 12 omitted due to inconsistent types. DP 138 cycle scheduling is not implemented.
- **TOQCB2L:** packed phase readings on DPs 6–8. DP 109 omitted. Writes on both Tongou models are not hardware-verified. Do not rely on these profiles for electrical protection.
- **4P v3:** compared with local diagnostics and cloud model `000004jonx`. The same model ID was [reported for SMTONOFF STB3L-125/WJ](https://github.com/make-all/tuya-local/issues/2813); the retail model is not confirmed. Uses DP 9 for 17 alarm flags. Protection blocks 17 and 18 are read-only and may be absent over LAN. Record names follow Smart Life; unverified units are omitted. See CONTROLS.md for writable commands. Do not trigger a fault to test the profile.

For reports, include the profile filename, firmware and integration versions, and redacted DP examples. Never post credentials, local keys, device IDs or full diagnostics.

The 4P definition adapts [TOMZN SWC32v4](https://github.com/make-all/tuya-local/blob/2026.12.0/custom_components/tuya_local/devices/tomzn_swc32v4_breaker.yaml). See [upstream copyright and permission notice](LICENSE-upstream.md).

## 4P · Smart Life protection records

| DP:code | Label | Russian |
|---|---|---|
| 17:3 | Overload | Перегрузка по мощности |
| 17:4 | Leakage current | Ток утечки |
| 17:5 | High temperature | Перегрев |
| 18:1 | Overcurrent | Превышение тока |
| 18:3 | Overvoltage | Повышенное напряжение |
| 18:4 | Undervoltage | Пониженное напряжение |
| 18:8 | Insufficient balance | Предупреждение о недостаточном балансе |

Each record has a threshold and a response. Insufficient balance is a prepaid credit warning, not phase imbalance. Labels do not establish valid write ranges. Missing local data does not mean protection is off.

**Upgrade:** Changing the four former numeric names (17:4, 17:5, 18:4, 18:8) changes the unique IDs of eight diagnostic entities. To retain those IDs, keep the previous YAML and edit only their display names in Home Assistant.

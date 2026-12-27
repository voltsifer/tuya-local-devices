# Tuya 4P 000004jonx — experimental / экспериментальная версия

Only for sh45wydgedautxda and Tuya Local (parser tested offline against 2026.12.0). Not verified on hardware. Countdown may switch a live circuit. Prepayment can disconnect power. Reset can erase energy history on the meter. A leakage test can trip the breaker. Do not test by triggering faults. Keep the four optional controls disabled unless their behavior is verified. Do not change safety limits based on this repository.

Профиль сохраняет 50 сущностей v2. В разделе настроек появится Countdown (0–86400 с). Четыре другие сущности отключены по умолчанию: Prepayment, Add prepaid energy, Reset energy counter и Leakage self test. Наличие в облаке не гарантирует работу через локальный протокол. Таймер может переключить нагрузку, режим предоплаты и тест утечки — обесточить ввод. Сброс показаний необратим. Не используйте эти команды для проверки установки.

## Optional offline generator / Генератор для подтверждённых диапазонов

Keep the default read-only protection sensors if local blocks are missing. Generate only for a specific unit after validating its complete local blocks and manufacturer settings. Never publish diagnostics. Install PyYAML if absent.

В исходном YAML блоки 17 и 18 доступны только для чтения. Для добавления регуляторов нужны свежая локальная диагностика после подключения и подтверждённые параметры из Smart Life для конкретного устройства. Облачный ответ вместо локальной диагностики не подходит. Не загружайте диагностику в GitHub.

`limits.json` — объект с ключами `17:3`, `17:4`, `17:5`, `18:1`, `18:3`, `18:4`, `18:8`. Указывайте только полностью подтверждённые записи. Значение каждого ключа — объект с целыми полями `min`, `max`, `step`, `current` и `mode` в единицах протокола. Режим 0 — только предупреждение, 1 — отключение. Не подставляйте примерные пределы. Генератор сверяет текущие значения, длину и порядок записей, но не определяет безопасные пределы и не устанавливает актуальность данных.

Run from repository root with private files outside the repository:

```sh
python3 tools/protection_controls.py devices/tuya_4p_sh45wydgedautxda.yaml ../local.json ../limits.json ../tuya_4p_sh45wydgedautxda.yaml
```

Each confirmed record adds a disabled number and select. The file is generated offline and is not installed automatically. Only use on the verified unit; the profile applies to all devices configured with this type. Restore the original YAML to remove controls. This does not undo changes made to the device.

По каждой записи добавляются отключённые по умолчанию number и select. Все устройства с этим профилем используют один YAML. При записи интеграция отправляет весь блок из своего кеша: не меняйте параметры параллельно через Smart Life и HA, не используйте устаревшие данные. Восстановление YAML не отменяет записанные настройки самого автомата.

# ChaChat Tools

**Our goal is to make private messaging easy to use, easy to adapt and easy to learn from.** We want families and small teams to be able to shape their own messenger, choose what it connects to and understand where their data goes.

We are developing ChaChat around Matrix and Element. We want to share reusable improvements with the wider Element community, from clearer call feedback to accessible controls. This is an independent project, unaffiliated with Element or the Matrix.org Foundation.

**Наша цель — чтобы каждый мог настроить мессенджер под свою жизнь и сам решать, с кем делиться данными.** Для одной семьи это крупная кнопка звонка и уведомление о протечке. Для небольшой команды — отчёт о работе сервера и голосовой помощник. Мы хотим развивать ChaChat, предлагать улучшения для Element и открыто объяснять, как повторить и изменить наши решения.

## What we want to build

- **A messenger people can shape.** Choose the controls, notifications and integrations that matter in each room. Keep ordinary messaging and calls usable with AI switched off.
- **Optional AI by text or voice.** Preview the exact message or transcript before sending it to a chosen model through an API. Ask for a background task and come back to the result in the same thread.
- **A way to learn by doing.** Use ChatGPT to explore how a feature works and Codex to help write tests. Publish small, reproducible exercises that anyone can complete without an AI account. Share useful fixes and test cases with upstream developers.

## Available today

This repository contains an offline diagnostic tool for self-hosted Matrix services. The messenger features and AI integrations above are [proposals](ROADMAP.md).

**Why this exists.** A service can answer once while an incident is still open. A call can connect without video packets leaving the sender. This tool keeps those signals separate. Run it on a small synthetic example before connecting any monitoring system.

[Русское руководство](docs/guide.ru.md) · [Что сделано в ChaChat](docs/features.ru.md) · [Roadmap](ROADMAP.md) · [Contributing](CONTRIBUTING.md)

## Try it in one minute

Python 3.10+ and its standard library. Run from the repository root.

~~~sh
python chachat.py examples/demo.json
python chachat.py examples/demo.json --html report.html
python -m unittest discover -s tests -v
~~~

Open **report.html** locally. To generate another report choose a fresh filename. No account, external assets, server connection or credentials required.

| Demo observation | Interpretation |
| --- | --- |
| matrix down at sample 4, recovered at 8 | Three consecutive failures open the incident. Three successes close it. |
| backups OK, incident open | Only one good sample since the failure. |
| First call shows observed audio and zero video | Check whether the camera was enabled before investigating transport. |
| Third call shows unknown twice | There was no measurement. |

## Input contract

Supply a small local UTF-8 JSON object with exactly two keys. See [the fixture](examples/demo.json).

* **checks** maps any subset of matrix, calls, backups, site and home to ordered arrays of true (success), false (failure) or null (missing). Missing data breaks a streak and preserves the incident state. Samples are numbered from one within each service. Each run starts with no open incident. Include history for incidents spanning multiple windows.
* **calls** is a list of independent windows. Each contains audio and video, the nonnegative integer increases in outbound RTP packet counters, or null. Use null across a counter reset. A positive delta says nothing about remote playback.

The default output is JSON. Each service includes the last sample, open flag and transition history. Call order is preserved. The HTML view uses the same result. This release has no collector, persistent storage, live bot, remote commands or Element client patches. Never pass raw logs or identifiers. The published implementation recreates a small part of a private deployment with synthetic data.

MIT licensed. See [LICENSE](LICENSE).

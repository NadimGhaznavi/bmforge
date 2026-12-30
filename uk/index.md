---
layout: single
title: "BMForge"
permalink: /uk/
lang: uk
locale: uk
language_name: Українська
translation_key: bmforge-home
---

**Передайте Codex інженерні стандарти проєкту.** Зберігайте закріплені версії навичок разом із кодом. Застосунок працює незалежно від BMForge.

[Налаштувати Codex]({{ site.baseurl }}{% link uk/pages/codex-skills.md %}){: .btn}
[Каталог компонентів]({{ site.baseurl }}{% link uk/pages/technical-reference.md %}){: .btn}
[Модель проєкту (EN)]({{ '/pages/project-model/' | relative_url }}){: .btn}

[![Один архітектор керує проєктами BMDynIP, MyCount і DevLog. Кожен має агента Codex, закріплені версії навичок BMForge й окремий репозиторій GitHub. Архітектор окремо схвалює операції BMOps із FreeIPA та K3s.]({{ '/pages/images/project-skills.uk.svg' | relative_url }}){: width="1536"}]({{ '/pages/images/project-skills.uk.svg' | relative_url }})

Один архітектор керує агентами Codex у проєктах [BMDynIP](https://bmdynip.osoyalce.com/),
[MyCount](https://mycount.osoyalce.com/) і [DevLog](https://devlog.osoyalce.com/).
Кожен агент використовує закріплені в проєкті версії навичок BMForge, щоб
писати код і тести в окремому репозиторії цього проєкту на GitHub.

Коли застосунку потрібна інфраструктура, агент використовує квиток Kerberos
власника проєкту, щоб замовити послуги в [BMOps (EN)]({{ site.baseurl }}{% link pages/component-bmops.md %}).
BMOps використовує FreeIPA для облікових даних і сертифікатів. Для розгортання
агент зазначає тег випуску проєкту. Після перевірки образу контейнера в BMOps
архітектор може схвалити розгортання цього образу в K3s.

[Як я працюю зі штучним інтелектом у Bear & Moose (EN)](https://ai.osoyalce.com/#how-i-work-with-ai-at-bear--moose)

[Unified Process (EN)]({{ site.baseurl }}{% link pages/component-up-docs.md %}) · [Тестування (EN)]({{ site.baseurl }}{% link pages/component-testing.md %}) · [Інженерний контракт (EN)]({{ site.baseurl }}{% link pages/engineering-contract.md %})

## Як BMForge перевіряє навички

У [моделі проєкту (EN)]({{ '/pages/project-model/' | relative_url }}) виберіть **Checkout manager**.
Перейдіть до **Reject an incomplete inventory**, щоб з’ясувати, чому оператор
отримує пояснення замість переліку відмінностей. Посилання на джерело
відкриє сценарій у відповідній версії.

[Настільний переглядач BMUml (EN)]({{ '/pages/bmforge-browser/' | relative_url }}) показує окрему чернетку UC-001 у базі даних SQL.

[Що нового (EN)]({{ site.baseurl }}{% link CHANGELOG.md %}) · [GitHub](https://github.com/NadimGhaznavi/bmforge) · [Bear & Moose](https://osoyalce.com)

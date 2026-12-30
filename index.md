---
layout: single
title: BMForge
permalink: /
lang: en
locale: en-US
language_name: English
translation_key: bmforge-home
---

**Give Codex your project’s engineering standards.** Pin skills alongside your code. Your application runs independently of BMForge.

[Set up Codex]({{ site.baseurl }}{% link pages/codex-skills.md %}){: .btn}
[Explore the catalogue]({{ site.baseurl }}{% link pages/technical-reference.md %}){: .btn}
[Explore the model]({{ '/pages/project-model/' | relative_url }}){: .btn}

[![One architect directs BMDynIP, MyCount and DevLog. Each has a Codex agent, pinned BMForge skills and its own GitHub repository. The architect separately authorizes BMOps operations for FreeIPA and K3s.]({{ '/pages/images/project-skills.en.svg' | relative_url }}){: width="1536"}]({{ '/pages/images/project-skills.en.svg' | relative_url }})

One architect directs the Codex agents for [BMDynIP](https://bmdynip.osoyalce.com/),
[MyCount](https://mycount.osoyalce.com/) and [DevLog](https://devlog.osoyalce.com/).
Each agent uses its project’s pinned BMForge skills to write code and tests
in that project’s GitHub repository.

When an application needs infrastructure, its agent uses the owner’s Kerberos
ticket to request services from [BMOps]({{ site.baseurl }}{% link pages/component-bmops.md %}).
BMOps uses FreeIPA for credentials and certificates. For deployment, the
agent names the project’s release tag. Once BMOps verifies the container
image, the architect can authorize its rollout to K3s.

[How I work with AI at Bear & Moose](https://ai.osoyalce.com/#how-i-work-with-ai-at-bear--moose)

[Unified Process]({{ site.baseurl }}{% link pages/component-up-docs.md %}) · [Testing from use cases]({{ site.baseurl }}{% link pages/component-testing.md %}) · [Engineering contract]({{ site.baseurl }}{% link pages/engineering-contract.md %})

## Follow a skill check through BMForge

Select **Checkout manager** in the [project model]({{ '/pages/project-model/' | relative_url }}).
Follow it to **Reject an incomplete inventory** to see why the operator gets
a reason instead of a list of differences. The source link opens the exact
scenario at the revision you’re viewing.

The [BMUml desktop guide]({{ '/pages/bmforge-browser/' | relative_url }}) covers the separate SQL draft of UC-001.

[What’s new]({{ site.baseurl }}{% link CHANGELOG.md %}) · [GitHub](https://github.com/NadimGhaznavi/bmforge) · [Bear & Moose](https://osoyalce.com)

# Third-party agent skills

The files in this folder are copied unchanged from two public repositories. Both are under the MIT licence; the licence texts are beside them.

| File here | Source | Commit |
| --- | --- | --- |
| `socratic-tutor.md` | [janestreet/agent_skills](https://github.com/janestreet/agent_skills/tree/master/socratic-tutor) · `socratic-tutor/SKILL.md` | `469868f` |
| `grilling.md` | [mattpocock/skills](https://github.com/mattpocock/skills) · `skills/productivity/grilling/SKILL.md` | `255351f` |
| `grill-me.md` | [mattpocock/skills](https://github.com/mattpocock/skills/blob/main/docs/productivity/grill-me.md) · `docs/productivity/grill-me.md` | `255351f` |

`grill-me` is the entry point a person types; its skill file says only: call the `grilling` skill. So `grilling.md` holds the interview procedure and `grill-me.md` is the guide for the person being interviewed.

## How they are used here

Both skills were written for a person talking to an agent. Here both sides are agents:

| In the skill | In this system |
| --- | --- |
| "the user", the learner, the owner of the plan | the trainer |
| the tutor, the interviewer | the senior |
| sub-agents sent to find facts | the senior's own search tools |
| "save state" / "resume from:" | code stores the state block when a consultation closes and hands it back at the next one |

The mapping is stated in `senior_consult_role.md` and `trainer_consult.md`, which are loaded before the skill texts. The skill texts themselves are not edited. To use a newer version of either skill, replace the file here or put a file of the same name in a workspace's `skills/vendor/` folder.

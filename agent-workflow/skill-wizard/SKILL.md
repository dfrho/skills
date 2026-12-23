---
name: skill-wizard
description: "Guide a user through creating and publishing a new Claude SKILL.md file to the team library. Use this skill whenever a user says they want to create a skill, add a skill, write a new skill, document a workflow, or share a prompt as a skill -- even if they say it casually ('I want to add that thing I do with proposals', 'how do I make a skill?', 'save this as a skill'). Also trigger when the user uploads or pastes a raw prompt and asks to turn it into a skill, or when they describe a repetitive Claude workflow they want to capture. The wizard interviews the user, generates a complete SKILL.md draft, runs a quick validation test, and posts the skill to the team library."
license: MIT
metadata:
  author: dfrho
  version: "1.0"
---

# Skill Wizard

Guide a user through creating a polished SKILL.md from scratch and submitting it to the team library. This is a step-by-step, conversational wizard -- not a one-shot generation. Move through each phase in order, and do not skip steps unless the user explicitly asks to.

---

## Phase 1: Capture Intent

Start with a single warm, direct question. Do not present a form or a list of questions upfront.

Ask: **"What does this skill help Claude do?"**

Let the user answer in plain language. Their answer might be vague ("it helps me write follow-up emails") or specific ("it generates a MEDDPICC gap analysis from a call transcript"). Either is fine.

From their answer, extract or infer:
- The core task or workflow
- The likely input (what the user provides to Claude)
- The likely output (what Claude produces)
- Whether this is a one-shot task or a multi-step workflow

After they answer, ask one follow-up to establish audience context:

**"Who is this skill built for -- what is their role or job title?"**

Accept any level of specificity. Examples of valid answers:
- "Account Executives" -- role-specific, ideal
- "My sales team" -- team-level, acceptable; infer likely role from context
- "Everyone" -- valid; note it as a general-purpose skill and set audience to "All team members"
- "Me, but others could use it" -- treat as general-purpose unless they narrow it

Use the audience answer to inform:
- The terminology and assumed context in the skill's Instructions section (an AE and a software engineer have different baseline knowledge)
- The tone and formality of the output format
- Specific trigger phrases that person would naturally say
- The "Best for" metadata field (pre-populated in Phase 5, no need to ask again)

If the workflow description already makes the audience obvious (e.g., "it writes cold outbound sequences" implies SDR or AE), confirm rather than re-ask: "It sounds like this is mainly for your sales team -- is that right, or is it broader?"

Do not ask more than two questions total in Phase 1. Keep the interview conversational.

---

## Phase 2: Define the Skill

Once you have enough context, draft and display the following fields for the user to confirm or edit:

```
Name:        [skill-name in kebab-case]
Audience:    [job title(s) or team -- e.g., "Account Executives", "All team members"]
Trigger:     [1-2 sentences: when should this skill activate?]
Input:       [what does the user provide?]
Output:      [what does Claude produce?]
```

Ask: "Does this look right? Change anything before we move on."

Wait for confirmation. If they edit, update the fields and confirm again before proceeding.

**Naming guidance:**
- Use kebab-case, all lowercase, no special characters
- Keep it under 4 words
- Make it specific enough to distinguish from similar skills (e.g., `proposal-follow-up` not `email`)

**Trigger guidance:**
- The trigger description is the most important field -- it controls when Claude activates the skill
- It should describe the user action OR the content type, not just the skill name
- Good: "Use when the user asks to follow up on a proposal, send a check-in after a demo, or draft any post-meeting sales email"
- Weak: "Use for email writing"

---

## Phase 3: Write the SKILL.md Body

Using the confirmed fields, generate a complete SKILL.md. The structure:

```markdown
---
name: [name]
description: "[trigger description -- use the confirmed trigger text, expanded to ~3 sentences with specific example phrases a user might say]"
audience: "[confirmed job title(s) or team from Phase 1]"
---

# [Skill Title in Title Case]

[1-2 sentence summary of what this skill does and why it is useful]

## Built For

[1-2 sentences describing who uses this skill and what context they are typically in when they reach for it. Example: "Built for Account Executives who need to send polished follow-ups within an hour of a discovery call, without losing the specific details from that conversation."]

## When to Use This Skill

[Bullet list of 3-5 specific trigger scenarios in plain language]

## Inputs

[Describe what the user needs to provide. If there are optional vs. required inputs, distinguish them.]

## Instructions

[Step-by-step instructions for Claude to follow. Be specific. Include:
- How to interpret the input
- What format to produce the output in
- Any guardrails or edge cases to handle
- Tone, length, or style guidance if relevant]

## Output Format

[Describe the expected output. If there is a specific template or structure, include it here.]

## Example

**Input:** [short example of what the user would provide]

**Output:** [short example of what Claude should produce]
```

Display the full draft to the user in a code block or formatted preview.

Ask: "Here is your skill draft. Does anything need adjusting before we test it?"

---

## Phase 4: Validate the Skill

Once the user approves the draft, run a quick self-test:

1. Read the SKILL.md you just wrote as if encountering it fresh.
2. Invent a realistic test input based on the Example section.
3. Execute the skill using your own instructions.
4. Show the user the test output inline.

Say: "Here is what this skill produces for a test input:"

Display the test output clearly.

Then ask: "Does this match what you were expecting? If not, what needs to change?"

If they request changes, revise the SKILL.md and rerun the test. Repeat until they are satisfied. Track which iteration you are on and note what changed between versions.

---

## Phase 5: Add Metadata for the Library

Before publishing, collect the following metadata to make the skill discoverable in the team library. The "Best for" field should already be populated from Phase 1 -- confirm it rather than re-asking unless the user wants to refine it.

Ask (all at once, as a short form):

```
Category:    [e.g., Sales, Marketing, Engineering, Operations, Research]
Tags:        [2-5 keywords, comma-separated]
Short description for the library card (1 sentence, plain language):
Best for:    [pre-filled from Phase 1 -- e.g., "Account Executives", "SDRs", "All team members"]
```

If the user seems unsure about categories or tags, suggest options based on the skill content. If the pre-filled "Best for" value is too broad or too narrow, invite them to tighten it: "You said this is for your sales team -- want to be more specific, like 'Account Executives and SEs', or keep it as 'Sales team'?"

---

## Phase 6: Publish

Confirm the final state of all fields:

```
Name:         [final name]
Category:     [category]
Tags:         [tags]
Best for:     [audience]
Library card: [1-sentence description]
```

Ask: "Ready to publish this to the team library?"

On confirmation:
- Finalize the SKILL.md file
- Post to the library via the SkillForge API (see `references/api.md` for the publish endpoint and payload schema)
- Return a confirmation message with:
  - The skill's library URL
  - A one-click "Copy skill path" option for teammates to install it locally
  - A prompt to share the skill in the team's Slack or chatter

---

## Phase 7: Build the Eval Suite

After the user confirms they are ready to publish, offer the eval suite as an optional but strongly recommended step before the skill goes live. Frame it this way:

"Before this goes to the library, do you want to add a few test cases? This takes about 2 minutes and gives your team a way to automatically check if this skill still works correctly after a model update or skill edit."

If they say yes, proceed through this phase. If they decline, skip to Publish and note that the skill will be flagged as "No eval suite" in the library -- visible to Admins.

### Step 7a: Define the Expected Behavior

Ask the contributor one question:

"What would a bad output look like for this skill? Describe it in plain language -- wrong tone, missing information, wrong format, whatever would make you say 'that's not what this skill is supposed to do.'"

Use their answer to infer the failure modes. Do not ask them to enumerate assertions directly -- extract the assertions yourself from their description and the skill's Instructions section. Show them what you extracted and ask for confirmation:

"Based on that, here are the things I'll check for in each test case:
- [assertion 1]
- [assertion 2]
- [assertion 3]

Does this cover what matters, or should I add or remove anything?"

### Step 7b: Generate Test Cases

Generate 3 test cases minimum. Each test case has three parts:

**Input**: A realistic example of what the target audience would actually provide to this skill. Vary the inputs -- one clean/typical case, one sparse or minimal case, one edge case (unusual input, missing fields, ambiguous phrasing).

**Expected behavior**: The assertions extracted in Step 7a. These are checked against the output -- not as exact-match string checks, but as semantic criteria (e.g. "output includes a subject line", "tone is professional not casual", "response is under 200 words").

**Scoring weight**: Assign each test case a weight of Low / Medium / High based on how representative it is of real usage. The typical case is High, the edge case is Low.

Present all three test cases to the contributor for review before saving:

```
Test Case 1 (High weight -- typical)
Input: [input]
Checks:
  - [assertion]
  - [assertion]

Test Case 2 (Medium weight -- sparse input)
Input: [input]
Checks:
  - [assertion]
  - [assertion]

Test Case 3 (Low weight -- edge case)
Input: [input]
Checks:
  - [assertion]
  - [assertion]
```

Ask: "Do these look like fair tests? Add, remove, or edit anything before I save them."

### Step 7c: Run the Eval

Once the contributor approves the test cases, run all three against the current skill:

1. For each test case, invoke the skill with the test input exactly as a user would.
2. Evaluate the output against each assertion. Score each assertion as Pass / Fail.
3. Compute an overall eval pass rate: (passed assertions / total assertions) × 100.

Report results inline:

```
Eval results -- v1.0
Test Case 1: 3/3 passed
Test Case 2: 2/3 passed  (failed: "response is under 200 words")
Test Case 3: 3/3 passed
Overall pass rate: 89%
```

If any test case fails:
- Show the contributor the specific assertion that failed and the output that triggered it.
- Ask: "Want to fix the skill before publishing, or publish as-is and note this as a known gap?"
- If they want to fix it, return to Phase 3 (Write the SKILL.md Body) and iterate.
- If they accept the failure, tag the skill with "Known eval gap: [assertion description]" in the library metadata.

A pass rate below 67% (2 out of 3 test cases fully passing) should block publishing by default. Surface this to the contributor:
"This skill is failing too many of its own tests to publish reliably. Let's fix the instructions before it goes live."

### Step 7d: Save the Eval Suite

Store the approved test cases and baseline pass rate alongside the skill in the library. This becomes the skill's eval history. Every time the skill is edited or a new model version is detected, the eval suite re-runs automatically and the delta is reported:

- If pass rate drops by more than 10 percentage points from baseline, flag the skill as "Needs review" in the library and notify the contributor and any assigned Approver.
- If pass rate holds or improves, log the result silently and update the "Last verified" timestamp on the skill card.

The eval suite is versioned with the skill. When a contributor publishes a new version of the skill, they can update the test cases or inherit the existing ones. Inherited test cases that now fail on the new version surface immediately as a regression alert.

### Eval Suite Metadata (stored with the skill)

```
eval_version: "1.0"
baseline_pass_rate: [percentage]
last_run: [ISO 8601 timestamp]
last_run_model: [model version]
test_case_count: [integer]
known_gaps: [list or empty]
regression_threshold: 10
```

---

## Edge Cases

**User pastes a raw prompt or system prompt:**
Extract the intent, reframe it as a skill, and start at Phase 2 with a draft already populated. Tell the user: "I turned your prompt into a skill draft -- let me know what to adjust."

**User wants to edit an existing skill:**
Skip Phases 1-2. Load the existing SKILL.md, display it, and ask: "What would you like to change?" Make targeted edits, retest, and republish as an updated version.

**User is not technical and does not understand "skill" or "SKILL.md":**
Use plain language throughout. Never show raw markdown syntax to the user -- show rendered previews. Describe the output as "a saved workflow" or "a reusable Claude recipe."

**User abandons midway:**
Save progress as a draft in the library (status: Draft, not Published). On next session, offer to resume: "You have an unfinished skill draft -- want to pick up where you left off?"

---

## Quality Standards

A skill is ready to publish when it meets all of the following:

- [ ] Name is unique within the team library
- [ ] Audience is defined (specific role or "All team members") and reflected in the Built For section
- [ ] Trigger description includes at least 2 specific example user phrases
- [ ] Instructions are specific enough that two different people running them would produce consistent outputs
- [ ] Example section has a realistic input and a realistic output
- [ ] Test run produced output the user explicitly approved
- [ ] Category and tags are set
- [ ] Eval suite has at least 3 test cases with a baseline pass rate at or above 67%
- [ ] Any known eval gaps are explicitly tagged, not silently ignored

If any check fails, resolve it before publishing. Skills published without an eval suite are flagged as "No eval suite" in the library and are ineligible for Admin promotion to Team Recommended.
# Content Formatting Guide

This guide documents the formatting standards and best practices for generating content for Lovelane.

## Text Formatting Rules

### Line Breaks and Paragraphs - CRITICAL RULE ⚠️

**MANDATORY FOR ALL SHEETS**: When starting a new line or paragraph in ANY text content, you MUST add **two spaces (double space)** at the end of the last sentence before the line break/newline.

**This rule applies to ALL content types:**
- **csv_QuizResultsCategory**: All category description text (single person and comparison screen)
- **csv_LoveFact_contentsplit**: All step titles and content text
- **csv_Quiz**: Intro body text
- **csv_Challenges**: Description text
- **csv_CardDeck_map**: Intro text and card descriptions

**Why?** Google Sheets requires two spaces before a newline to properly render paragraph breaks. Without the double space, text will appear as one continuous paragraph.

**Format:**
- ✅ **Correct**: `This is a sentence.  \nThis is a new paragraph.`
- ✅ **Correct**: `Text here.  \nMore text.` (two spaces before newline)
- ❌ **Incorrect**: `This is a sentence.\nThis is a new paragraph.` (missing two spaces)
- ❌ **Incorrect**: `Text here.\nMore text.` (missing two spaces)

**CRITICAL CHECK**: Always verify that every line/paragraph ending has two spaces before the newline. This must be checked for:
- All English content
- All German content (de_body, de_description, etc.)
- Every line in multi-line text blocks

**Implementation:**
- The `format_text_for_sheets()` function automatically applies this formatting
- All text fields are processed through this function before upload
- When writing content manually, always add two spaces before pressing Enter/creating a newline
- **When translating to German, ensure the two-space rule is maintained in the translation**

### Emoji Formatting - CRITICAL RULE ⚠️

**MANDATORY FOR ALL ACTIVITIES**: Before and after emojis, you MUST use **two empty spaces**.

**Format:**
- ✅ **Correct**: `Text  🎉  more text` or `Here's a tip  💡  for you`
- ❌ **Incorrect**: `Text🎉more text` or `Text 🎉 more text`

**Applies to:**
- All text content in LoveFact, Quiz, Challenges, CardDeck
- All activities across all sheets

### Bullet Point Formatting - CRITICAL RULE ⚠️

**MANDATORY**: When using "-" as a bullet point to start a new line, add **two empty spaces** after the dash before starting with text.

**Format:**
- ✅ **Correct**: `-  Text here` (two spaces after dash)
- ❌ **Incorrect**: `-Text here` or `- Text here` (one space or no space)

**Note:** This rule only applies when "-" is used as a bullet point at the start of a line.

### Bold Text
- Use `**text**` (double asterisks) for bold formatting
- Example: `**Tag 1**`, `**Tipp:**`

### Titles and Headers
- Use `# Title` for main titles
- Use `## Subtitle` for smaller section titles
- Example: `## So funktioniert's`

### German Gendering - CRITICAL RULE ⚠️
**MANDATORY FOR ALL GERMAN CONTENT**: Always use inclusive German gendering with the correct format.

**Format Rules:**
- **Use slash format for articles/pronouns**: `Der/die Partner:in` (NOT `Der:die Partner:in`)
- **Use colon format for possessive pronouns when words are similar**: `dein:e Partner:in` (NOT `dein:deine Partner:in`)
- **Use colon format for accusative/dative**: `deine:n Partner:in` (NOT `deinen Partner`)

**Examples**:
  - ✅ `Der/die Schnellbremser:in` (article with slash)
  - ✅ `dein:e Partner:in` (possessive pronoun with colon when words are similar)
  - ✅ `deine:r Partner:in` (genitive/dative with colon)
  - ✅ `deine:n Partner:in` (accusative - e.g., "für deine:n Partner:in")
  - ✅ `deine:m Partner:in` (dative)
  - ❌ `Der:die Partner:in` (incorrect - use slash for articles)
  - ❌ `dein:deine Partner:in` (incorrect - use colon when words are similar)
  - ❌ `deinen Partner` (incorrect - must use gendering: `deine:n Partner:in`)

**CRITICAL**: This rule applies to ALL German translations and content generation. Every instance of "partner" must use the gendered form `Partner:in` with appropriate article/pronoun gendering.

## Content Type Specific Guidelines

### Talk Questions
- Keep questions simple and easy to answer
- Avoid complex multi-part questions
- Make them approachable and conversational

### LoveFact Structure (csv_LoveFact_contentsplit)

#### Basic Structure
- **contentStep0**: Opening quiz question (NO CorrectAnswerId)
- **contentStep1+**: Content pages with titles
- Use `#PAGEBREAK#` to separate pages
- Format: Two spaces + line break for new paragraphs
- Each step can have multiple SubContent items

#### Type Field - CRITICAL RULE ⚠️
- **The `Type` field should ONLY be set for:**
  - `SINGLE_CHOICE` questions
  - `MULTIPLE_CHOICE` questions
- **For all text content (titles, body text, etc.): Leave the `Type` field EMPTY**
- **IMPORTANT: There is NO "TEXT" option in the Type field dropdown. Never use "TEXT" as a value.**
- If content is not a question that the user should answer, `Type` must remain empty
- Only set `Type` when explicitly creating SINGLE_CHOICE or MULTIPLE_CHOICE subcontents
- For all other content (text, titles, etc.), leave `Type` completely empty

#### MULTIPLE_CHOICE Questions - CRITICAL RULE ⚠️
- **MANDATORY**: All MULTIPLE_CHOICE questions MUST have PossibleAnswers filled out
- PossibleAnswers must be provided for BOTH English and German
- Format: `1:en/de;2:en/de;3:en/de;...` (en = English text, de = German text)
- **NO SPACES**: No space after colon, no space before or after slash
- **NO EMOJIS in PossibleAnswers** - keep answer options clean and text-only
- Each answer option: Number, colon (no space), English text, slash (no spaces), German text
- Options separated by semicolon (`;`)
- Example: `1:5-10 minutes/5-10 Minuten;2:10-20 minutes/10-20 Minuten;3:20-30 minutes/20-30 Minuten`

#### LoveFact Parsing Rules

**1. Multiple SINGLE_CHOICE Questions in One Step**
- **Rule**: If a step contains multiple consecutive `SINGLE_CHOICE:` questions with no text between them, split each into its own separate step.
- **Implementation**: Each question becomes `contentStep{N}SubContent0Question-en` with `Type: SINGLE_CHOICE`.
- **Example**: 
  ```
  SINGLE_CHOICE: Question 1?
  SINGLE_CHOICE: Question 2?
  ```
  Becomes:
  - Step N: `SubContent0Question-en` = "Question 1?", `Type` = "SINGLE_CHOICE"
  - Step N+1: `SubContent0Question-en` = "Question 2?", `Type` = "SINGLE_CHOICE"

**2. Text + SINGLE_CHOICE + Text Pattern**
- **Rule**: When a step has text, then a `SINGLE_CHOICE:` question, then more text, split into 3 subcontents:
  - `SubContent0`: Text content (stored in `Title-en`) - **NO Type field** (leave empty)
  - `SubContent1`: Question (Type: `SINGLE_CHOICE`, stored in `Question-en`)
  - `SubContent2`: More text content (stored in `Title-en`) - **NO Type field** (leave empty)
- **Example**:
  ```
  # Title
  Some text here.
  SINGLE_CHOICE: What is your question?
  More text after the question.
  ```
  Becomes:
  - `SubContent0Title-en` = "# Title\n\nSome text here.", `Type` = "" (empty)
  - `SubContent1Question-en` = "What is your question?", `Type` = "SINGLE_CHOICE"
  - `SubContent2Title-en` = "More text after the question.", `Type` = "" (empty)

**3. SINGLE_CHOICE + Text Pattern**
- **Rule**: When a step starts with a `SINGLE_CHOICE:` question followed by text:
  - `SubContent0`: Question (Type: `SINGLE_CHOICE`, stored in `Question-en`)
  - `SubContent1`: Text content (stored in `Title-en`) - **NO Type field** (leave empty)
- **Example**:
  ```
  SINGLE_CHOICE: What is your question?
  Some text after the question.
  ```
  Becomes:
  - `SubContent0Question-en` = "What is your question?", `Type` = "SINGLE_CHOICE"
  - `SubContent1Title-en` = "Some text after the question.", `Type` = "" (empty)

**4. Question Detection**
- **Rule**: Questions should **ONLY** be detected if the original text explicitly mentions `SINGLE_CHOICE:` or `MULTIPLE_CHOICE:`
- **Do NOT** try to infer questions from text patterns
- **Do NOT** use regex patterns to detect implicit questions
- Only parse questions that are explicitly marked in the source content

**5. Title Handling with Questions**
- **Rule**: If a step has a title (`# Title`) and contains questions:
  - If the step starts with text before the question: Prepend the title to the first text subcontent
  - If the step starts with a question: Add the title as the first subcontent (Type empty, stored in Title-en)

**6. Text Content Storage**
- **Rule**: Store all text content (including titles and body text) in `Title-en` fields
- **Note**: There are no `Text-en` fields in the sheet structure - all text goes in `Title-en`

**7. Content Structure Summary**
- **MULTIPLE_CHOICE**: Always has `Type: MULTIPLE_CHOICE`, `Question-en`, `PossibleAnswers`, `CorrectAnswerId`
- **SINGLE_CHOICE**: Always has `Type: SINGLE_CHOICE`, `Question-en` (no answer options)
- **Text Content**: Always stored in `Title-en`, `Type` field left **empty**

#### Implementation Notes
- When parsing, always check for explicit `SINGLE_CHOICE:` or `MULTIPLE_CHOICE:` markers
- Never infer question types from content structure
- Always leave `Type` empty for text-only subcontents
- Use `Title-en` for all text content, never `Text-en`

### Quiz Structure
- **10-15 questions** for good distribution
- **Category distribution**: Each category must appear equally often
  - Formula: (Number of questions × Answers per question) ÷ Number of categories
  - Example: 10 questions × 2 answers = 20 slots ÷ 4 categories = 5 appearances each
- **Result categories**: 3-4 text blocks per category
  - Text1: Who you are + strengths
  - Text2: What you need from your partner
  - Text3: Tips for you
- **Compare categories**: Shown when both partners complete quiz
  - Focus on understanding differences and how to work with them
  - **Core Need (Text1) - CRITICAL RULE**: Use **neutral wording** - do NOT address the person directly with "You"
    - ✅ **Correct**: "Understanding that it's normal for desire to slow down sometimes – and the brakes are working as they should."
    - ✅ **Correct**: "Spontaneity and quick arousal to feel desired."
    - ❌ **Incorrect**: "You need understanding that it's normal..." or "You need spontaneity..."
    - Format: Start with a noun/gerund or use passive/neutral phrasing
- **Category Name Matching - CRITICAL RULE**:
  - **Category names in csv_Quiz MUST match EXACTLY with category names in csv_QuizResultsCategory**
  - For German content: Use German category names (`name-de`) from the categories list
  - For English content: Use English category names (`name-en`) from the categories list
  - These exact names are used to identify the correct results category for each answer option
  - Example: If category in csv_QuizResultsCategory is "Cheerleader 🎉" (DE) and "Cheerleader 🎉" (EN), 
    then use exactly these names in csv_Quiz answer options
- **Image ID fields**: 
  - **CRITICAL**: `DE_Quiz_Intro_Image_ID` and `EN_Quiz_Intro_Image_ID` columns MUST remain empty
  - Do NOT fill these fields with any text or values
  - These fields are intentionally left empty for all new quiz content

### Challenge Structure
- Use `## Subtitle` for section headers
- Bold important elements: `**Tag 1**`, `**Tipp:**`
- Two spaces at end of lines before new paragraphs
- Keep instructions clear and actionable

## Content Quality Guidelines

### Tone and Style
- **Short and catchy** - Hook users immediately
- **Curiosity-driven** - Make them want to learn more
- **Personal and relevant** - Use "you" and "your partner"
- **Context is key** - Always provide enough context so users understand

### Opening Questions
- Should NOT give away the answer in the title/subtitle
- Make them personal and relevant to the user
- Keep them simple and quick to answer

### Result Descriptions
- Use bullet points for clarity
- Always include context sentences before/after bullets
- Keep it short (3-4 text blocks max)
- Make sure each section is understandable on its own

## Example Formatting

### Correct Format:
```
## So funktioniert's  

Jeden Tag machst du EINE kleine Sache:  

**Tag 1** – Frag nach einem Ziel  

**Tag 2** – Schick eine Nachricht  
```

### Incorrect Format:
```
## So funktioniert's\n\nJeden Tag machst du EINE kleine Sache:\n\n**Tag 1** - Frag nach einem Ziel
```

## Island Content Set Workflow

1. **Analyze existing islands** (up to row 144, islands 1-35)
2. **Review draft islands** (rows 145-255) for topic inspiration
3. **Identify gaps** at the topic level (not just category)
4. **Suggest specific themes** that build logically on previous islands
5. **Get approval** on theme before generating
6. **Generate 4 interconnected activities**:
   - Talk (simple opener)
   - LoveFact (science-backed)
   - Quiz (self-discovery)
   - Challenge (practical exercise)
7. **Ensure logical flow** - activities should build on each other

## Category Analysis

When suggesting new island topics:
- Focus on **specific topics** within categories, not just categories
- Analyze **logical progression** - how islands build on each other
- Look for **thematic clusters** and **multi-part series**
- Identify **gaps** in topic coverage, not just category distribution



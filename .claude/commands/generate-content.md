# Generate Lovelane Content Set

You are helping the user generate a **thematically coherent content set** for the Lovelane app. This command guides them through the complete workflow: Generation → Review → Upload to Google Sheets with automatic Maps_overall documentation.

## What is a Content Set?

A content set is a collection of 4 different content types (Talk, LoveFact, Challenges, Quiz, or CardDeck) that all share a common theme. This creates a cohesive learning experience for app users.

## Step 1: Ask for Category (Optional)

Ask the user if they want to:
1. **Auto-select** (recommended): System picks a category that maximizes variety
2. **Choose specific category**: User selects from available categories

Available categories:
- Liebe & Verbundenheit
- Kommunikation
- Intimität & Sex
- Fun
- Fun Capybara
- And others...

Use the AskUserQuestion tool with these options.

## Step 2: Generate Content Set

Run the CLI command to generate a thematically coherent content set:

**Auto-select (recommended):**
```bash
python3 cli.py generate-set --skip-validation
```

**Specific category:**
```bash
python3 cli.py generate-set --category "Kategorie Name" --skip-validation
```

The system will:
- ✓ Select/use the specified category
- ✓ Generate a thematic topic (e.g., "Rituale der Verbundenheit im Alltag schaffen")
- ✓ Generate 4 content types that explore this theme
- ✓ For Fun categories: 4x Talk
- ✓ For other categories: 1 Talk + 1 LoveFact + 2 from (Challenges, Quiz, CardDeck)

Show the user:
- ✓ Category selected
- ✓ Theme generated (DE & EN)
- ✓ Content types generated
- ✓ File location

## Step 3: Review Content Set

Ask the user: "Möchtest du den Content Set reviewen bevor du ihn hochlädst?"

If yes, run:

```bash
python3 cli.py review-set data/staging/content_set_XXXXXXXX_XXXXXX.json
```

The review interface shows:
- Category and theme
- Preview of all content types
- Approve/reject option

**Note**: In non-interactive environments, skip review and proceed directly to upload.

## Step 4: Upload Content Set

Ask the user: "Möchtest du den Content Set jetzt zu Google Sheets uploaden?"

If yes, run:

```bash
python3 cli.py upload-set --yes data/staging/content_set_XXXXXXXX_XXXXXX_approved.json
```

**What happens during upload:**
1. ✓ Content uploaded to respective sheets (csv_Talk, csv_LoveFact, etc.)
2. ✓ **Marker-based insertion**: If INSERT_HERE markers are set, content inserted at those positions
3. ✓ **Maps_overall entry created**: Automatically documents the content set with category, theme, and content types

Show the upload summary:
- ✓ Content types uploaded
- ✓ Items per type
- ✓ Maps_overall entry created (row & order number)

## Step 5: Success Message

Congratulate the user and show:
- Total items generated and uploaded
- Maps_overall documentation created
- Thematic coherence achieved
- Next steps (check Google Sheets, set more markers, etc.)

## Advanced Feature: Marker-Based Insertion

Explain to users that they can control WHERE content is inserted:

1. Open Google Sheet
2. Go to desired tab (e.g., csv_Talk)
3. Write `INSERT_HERE` in Column A at desired row
4. Next upload will insert content at that position

Each content type uses its own marker in its respective sheet.

More details: See MARKER_INSERTION_GUIDE.md

## Legacy Single-Type Generation

If user specifically wants to generate only one content type (not recommended), they can still use:

```bash
python3 cli.py generate --type {TYPE} --count {COUNT}
```

But explain that **content sets are preferred** for thematic coherence.

## Error Handling

If any command fails:
1. Show the error message
2. Suggest fixes:
   - Check credentials (credentials.json)
   - Check API keys (.env file)
   - Check network connection
   - Check Google Sheets permissions
3. Offer to retry

## Notes

- Always use the TodoWrite tool to track progress through the workflow
- Be friendly and encouraging
- Explain what's happening at each step
- Show previews of generated themes and content
- Emphasize the thematic coherence advantage over single-type generation
- Mention automatic Maps_overall documentation

## Tips for Users

**Cost optimization:**
- One content set costs ~$0.15-0.25 (Claude API)
- Use `--skip-validation` to skip OpenAI embedding API

**Best practices:**
- Let the system auto-select categories for maximum variety
- Set INSERT_HERE markers for precise content placement
- Review themes before upload to ensure quality
- Generate multiple sets in batch, then upload all at once

# Troubleshooting

## The run says `failed` with `no_pdf`

The input directory has no `.pdf` file. Put exactly one PDF in `/input` and
re-run. The contract file is still written so the failure is inspectable.

## The run says `failed` with `parse_failed`

The PDF is truncated, encrypted or not a valid PDF. Check the file with a
normal PDF viewer. Do not expect assertions from a file the parser cannot
open; the Skill does not fabricate text.

## `status=partial` with `no_text_layer`

The PDF is a scan and no OCR backend is installed. Either install
`requirements-ocr.txt` (for example `rapidocr-onnxruntime`) or accept a partial
result with no assertions. The `uncertainty` array records the reason.

## `status=partial` with `low_assertion_count`

The paper may be mostly equations, tables or very short sections. Inspect
`document.md`; if the text is there but no relation cues match, add a
paper-specific relation only if it is genuinely in the source. Do not lower the
minimum threshold just to raise the count.

## A quote is not found in the PDF

`quote_fidelity < 1.0` means the exact sentence was not found in the joined
segments. This usually happens after a text encoding change or a manual edit of
`result.json`. Do not edit quotes. Re-run from the original PDF.

## The assertion's object is too long

Long objects are flagged `long_object`. The quote is still exact. For review,
read the source sentence and split the claim manually only if the sentence
contains two independent findings. Do not invent a shorter quote.

## A condition looks like an object

`object_is_condition` means the extractor moved a `when/under/for/with/in`
phrase into `conditions`. Check that the remaining object still names the
outcome. If not, leave the flag and treat the assertion as low confidence.

## `_contract_resolution.unresolved` is not empty

The case requested a field with no canonical equivalent. The field is present
as `null` and listed by name. Add a mapping only when the semantics are clear;
do not map arbitrary names to unrelated fields.

## OCR is installed but pages are still empty

Check that the OCR backend can import in the same Python environment. The
pipeline falls back to text extraction and reports `ocr_unavailable` rather
than failing the whole run. Page images that are blank or rotated may still
produce no text.

## Re-running produces a different assertion count

The parser and relation rules are deterministic for the same PDF and version.
A different count means the input PDF, the Skill version or the Python
dependencies changed. Record the `sha256` and the version in the review note.

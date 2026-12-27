# Research release verification and scope

## Completed

- Fresh public-source snapshot with manuscript PDFs and manuscript sources withheld, including from history. The original research repository and local manuscript candidate remain unchanged. Public layout separates data, notebook, score tables and full evidence.
- The archived ZIPs were deduplicated into their extracted evidence plus 69 unique supplemental scientific files; ten unique diagnostics or packaging/checksum files were withheld as nonessential. Private source references and local environment paths were replaced in selected historical files only. See `PUBLIC_PROVENANCE.json`. Exact frozen output text, gold data and numeric patch results were not edited. Static inspection of text, compressed transcript records, NPZ string arrays and PDF metadata found no obvious personal paths or common credential patterns after sanitation; this is not a comprehensive security or rights clearance.
- A clean committed export verifies 571 distributed evidence files and passes 14 tests. All scientific fields of all ten checkpoints' results equal those of the original private score object, and both native and additional patch result objects match exactly. 57,260 joined generations and 904 matched-native rows are present. No model weights included.
- Fresh Qwen2.5-0.5B Windows Vulkan run from the supported CLI: 136/136 raw replies and normal stop codes exactly match archived outputs; 136/136 prompt-render hashes match. 45.6 seconds on the tested device. Earlier exact Linux CPU trial: 125/136 raw/stop matches; separately retained. All notebook cells execute offline; 904 embedded prompt bodies and verbatim responses match the canonical archive. Model downloads are explicit in CLI and automatic only in live Colab cells.
- Refit from saved activations: 100/100 saved-head prediction vectors match; 96/100 independently refitted prediction vectors match and 80/100 weight hashes match on the current Windows NumPy runtime.
- Internal human Kiswahili validation completed by two Haki marketing staff members, as reported by the author. The blank historical blind review instrument is preserved, not presented as completed review evidence. No reviewer-level response data or agreement statistics were supplied. This does not imply external independent linguistic adjudication. The updated 52-page paper and updated 11-page Indaba draft include the acknowledgment, with scientific results unchanged. Both compiled and were visually reviewed; overlapping panel-2 plot legend in the Indaba draft was removed (caption identifies colors).
- Portable entry points, exact artifact checksums, data dictionary, tidy CSV, visual summary, dependency versions, checkpoint byte registry, model card/terms references, citation template and license-status documentation prepared. CI defined for Linux and Windows; the hosted workflows require a remote to execute.

## Remaining scientific and documentation work

1. The final paper author list, affiliations, venue formatting and citation are separate from this research release. Manuscripts are excluded.
2. Decide final licensing for original code and data. No blanket license or downstream commercial permission is granted; respect upstream model terms.
3. Hosted Ubuntu/Windows checks accompany the publication; report their actual outcomes separately. The attached machine has a CUDA-capable GPU but lacks the native Qwen checkpoint and GPU Torch environment; the cloud environment has no GPU. The complete eight-node standalone GPU run remains unverified; current CPU smoke, Windows live behavior and original archived full native grids are verified. No need to download large model/runtime files on the user's local network just to imply a complete check.
4. If available, add a non-identifying aggregate human-language review record with scope, procedure, and adjudication counts; never invent or disclose reviewer-level details without permission. Not a prerequisite to acknowledging the completed review, but needed for a quantitative language-validation claim.

No manuscript is distributed with this repository. No manuscript has been submitted by this release process.
## Seed disclosure follow-up

The 100 exact decoding runs and 100 exact external readout fits (true/permuted) are indexed in individual seed CSVs; all 600 arm-level rows include the joint counts. The English and Kiswahili primary seed tables and both readout-control tables are appended as four new pages to the 52- and 11-page manuscript PDFs. All original pages are preserved. The standalone notebook embeds the two per-seed result tables. No new inference or retraining was performed.

## Public snapshot exclusion

Five archival TeX tables/working text files, 10 PDFs, all paper-directory source files and manuscript-formatting scripts were withheld at the author's request. The checksum manifest and embedded notebook provenance count are updated for the actual 571 distributed evidence files. The 100 decoding outcomes, 600 arm counts and 100 external readout seed fits are retained; scientific score fields are unchanged.

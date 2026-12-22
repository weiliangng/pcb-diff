# Validation

The source comparison pipeline passes fifteen automated tests covering coordinate
placement and scale, exposure polarity, exact and tolerant subtraction,
metadata and filename matching, extra inner layers, explicit maps, missing
layers, archives, explicit translation and complete output publication.

Version 1.1.0 adds checks that more than twelve change groups are all exported
by default, every tolerance-surviving pixel is covered by an exported crop,
explicit crop limits and zero remain supported, and Before / Difference / After
panels preserve the source artwork while suppressing below-tolerance highlights.
The packaged CLI and GUI checks also verify unlimited crops and the panel layout.

Version 1.2.0 uses an offline interactive report. Source tests verify fitted
viewports retain every region and metadata is safely embedded. Browser checks
on the twelve-layer SCV2 report cover hover highlights, click-to-open crops,
keyboard controls, access beyond crop twelve, next/previous navigation, view
switching, empty layers, and a 390-pixel mobile viewport without horizontal overflow.

Version 1.3.0 reduces the visible report text and adds crop serial numbers beside
the change regions. Browser checks verify all 34 top-copper labels match their
crop serials, desktop labels do not overlap, their click targets resolve to the
correct region, and comparison metadata is collapsed on initial load. Numbered
labels were visually reviewed on desktop and a 390-pixel mobile viewport.

The tool has also been exercised against a real four-layer board. Its exact
rendered masks match the original comparison pixel-for-pixel. The all-artwork
mode successfully processed twelve exported layers, including masks, paste,
silkscreen, outline and documentation.

Every GitHub Actions Windows build runs comparisons through both packaged
executables before making them available. The graphical self-test initializes
Tcl/Tk, fills input fields, invokes Compare, waits for the actual worker to
finish and checks the resulting images, report and enabled report button.
The command-line self-test verifies version reporting and a known artwork edit.

The local Windows version 1.3.0 rebuild passed both packaged CLI and GUI
comparison checks, including unlimited crops, three-panel images, and the
interactive report's board viewer, numbered regions and crop dialog.
The GUI check required running outside the restricted execution session.
Actual RAR extraction with an external utility remains untested; ZIP input and
ZIP archives named .rar are covered by the automated tests. Excellon drill
files and electrical connectivity are outside the current comparison scope.

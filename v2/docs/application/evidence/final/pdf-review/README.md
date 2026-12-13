# PDF verification

The application renderer creates downloadable PDFs from authorized MySQL records. In the final Playwright run, synthetic consumer `VL-R4-C001` downloaded bill 80 and receipt 69. The second consumer received neutral 404 responses for both. Apple PDFKit reopened the downloaded bytes, verified the title and monetary text, and rendered each page for visual review.

The bill reconciles ₹426.83 across two nonzero progressive slabs and shows a zero balance after settlement. Receipt 69 shows the first ₹100.00 installment and the bill balance at the reporting cutoff, after both installments. [Downloaded bill](downloaded-bill.pdf) · [Bill preview](21-downloaded-bill.png) · [Downloaded receipt](downloaded-receipt.pdf) · [Receipt preview](21-downloaded-receipt.png) · [SHA-256 evidence](downloads.json)

Additional direct renderer checks used canonical bill 4 and receipt 3 from the isolated development database. Those samples show the distinct ₹525.00 academic reference example. [Canonical bill](canonical-bill.pdf) · [Canonical receipt](canonical-receipt.pdf)

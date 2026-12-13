# PDF rendering verification

The application PDF renderer generated these one-page samples with synthetic data independently selected through the isolated development MySQL read runtime. The bill uses canonical bill 4 and the receipt uses canonical payment 3. The bill shows ₹525.00 billed and paid, a zero balance and two nonzero marginal slab charges. The receipt shows ₹525.00 paid and the zero balance. Apple PDFKit reopened and rendered both pages on white for visual inspection and extracted the title and monetary text. The authenticated HTTP download journey remains a separate release gate.

[Bill sample](canonical-bill.pdf) · [Receipt sample](canonical-receipt.pdf)

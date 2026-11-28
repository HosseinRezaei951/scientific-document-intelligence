# Real-paper page comparisons: source PDF vs. extracted content

These examples show **a page from the source paper beside the content extracted from that page** by this project's MinerU workflow. They are selected from the real run included in [`output/mamba-v2/`](../output/mamba-v2/).

**Paper:** Albert Gu and Tri Dao, *Mamba: Linear-Time Sequence Modeling with Selective State Spaces*, arXiv:2312.00752v2 (2024). [Paper page](https://arxiv.org/abs/2312.00752v2) · [PDF](https://arxiv.org/pdf/2312.00752v2)

The page images are rendered from the source PDF. Text excerpts and the table below are copied from the actual generated Markdown; excerpts are shortened and lightly reformatted for readability. The examples are qualitative and do not imply perfect extraction.

## Page 2 — diagram, caption, prose, and equations

<table>
  <tr>
    <th width="50%">Source PDF page 2</th>
    <th width="50%">Extracted Markdown excerpt</th>
  </tr>
  <tr>
    <td valign="top"><img src="assets/mamba-page-02.jpg" alt="Rendered source PDF page 2" width="100%"></td>
    <td valign="top">
      <p><strong>Figure 1 caption extracted:</strong> (Overview.) Structured SSMs independently map each channel of an input x to output y through a higher dimensional latent state h. Prior SSMs avoid materializing this large effective state through alternate computation paths requiring time-invariance. Our selection mechanism adds input-dependent dynamics and a hardware-aware algorithm.</p>
      <p><strong>Equations extracted:</strong></p>
      <pre>h′(t) = A h(t) + B x(t)
hₜ = Ā hₜ₋₁ + B̄ xₜ
y(t) = C h(t)
yₜ = C hₜ</pre>
      <p><strong>Nearby text:</strong> “Concretely, S4 models are defined with four parameters (Δ, A, B, C), which define a sequence-to-sequence transformation in two stages.”</p>
    </td>
  </tr>
</table>

## Page 5 — two-column prose and an embedded figure

<table>
  <tr>
    <th width="50%">Source PDF page 5</th>
    <th width="50%">Extracted Markdown excerpt</th>
  </tr>
  <tr>
    <td valign="top"><img src="assets/mamba-page-05.jpg" alt="Rendered source PDF page 5" width="100%"></td>
    <td valign="top">
      <p><strong>Section heading extracted:</strong> 3.1 Motivation: Selection as a Means of Compression</p>
      <p>“We argue that a fundamental problem of sequence modeling is compressing context into a smaller state. In fact, we can view the tradeoffs of popular sequence models from this point of view.”</p>
      <p><strong>Figure 2 caption extracted:</strong> The standard Copying task involves constant spacing between input and output elements and is easily solved by time-invariant models. The Selective Copying task has random spacing and requires time-varying models that can selectively remember or ignore inputs depending on their content.</p>
    </td>
  </tr>
</table>

## Page 10 — text and a results table

<table>
  <tr>
    <th width="50%">Source PDF page 10</th>
    <th width="50%">Extracted Markdown excerpt</th>
  </tr>
  <tr>
    <td valign="top"><img src="assets/mamba-page-10.jpg" alt="Rendered source PDF page 10" width="100%"></td>
    <td valign="top">
      <p><strong>Section extracted:</strong> 4.1.1 Selective Copying</p>
      <p>“The Selective Copying task prevents this shortcut by randomizing the spacing between tokens.”</p>
      <p><strong>Table 2 — extracted Markdown:</strong></p>
      <pre>| Model | Arch. | Layer | Acc. |
| --- | --- | --- | --- |
| S4 | No gate | S4 | 18.3 |
| - | No gate | S6 | 97.0 |
| H3 | H3 | S4 | 57.0 |
| Hyena | H3 | Hyena | 30.1 |
| - | H3 | S6 | 99.7 |
| - | Mamba | S4 | 56.4 |
| - | Mamba | Hyena | 28.4 |
| Mamba | Mamba | S6 | 99.8 |</pre>
    </td>
  </tr>
</table>

## Attribution and caveats

The source paper is licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Page images and excerpts here are adapted from Gu and Dao, *Mamba: Linear-Time Sequence Modeling with Selective State Spaces*, arXiv:2312.00752v2. The page images were rendered from the PDF; the text excerpts were produced by MinerU 4.2.3 as part of this repository's extraction run. The original PDF is not included. Attribution and further extraction details are also in [`output/mamba-v2/README.md`](../output/mamba-v2/README.md).

The full extracted document is available as [Markdown](../output/mamba-v2/mamba-v2.md), with [extracted assets](../output/mamba-v2/assets/images/) and [run report](../output/mamba-v2/extraction_report.json). Some OCR/layout artifacts remain in the extraction; compare against the source before using it as research data.

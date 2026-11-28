# Real extraction samples

These examples compare tightly cropped source-paper regions with corresponding output from this project's actual **MinerU 4.2.3 Standard-tier** extraction. The source crops show only the relevant paragraph, table, or equation—not whole-page screenshots.

**Paper:** Albert Gu and Tri Dao, *Mamba: Linear-Time Sequence Modeling with Selective State Spaces*, [arXiv:2312.00752v2](https://arxiv.org/abs/2312.00752v2). The paper is licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The examples below are attributed to the authors and the paper.

## 1. Paragraph extraction — Selective Copying (PDF page 10)

### Source crop

![Source paragraph cropped from PDF page 10](assets/page10-selective-copying.jpg)

### Extracted text

> The Copying task is one of the most well-studied synthetic tasks for sequence modeling, originally designed to test the memorization abilities of recurrent models. As discussed in Section 3.1, LTI SSMs (linear recurrences and global convolutions) can easily solve this task by only keeping track of time instead of reasoning about the data; for example, by constructing a convolution kernel of exactly the right length (Figure 2). This was explicitly validated in earlier work on global convolutions (Romero et al. 2021). The Selective Copying task prevents this shortcut by randomizing the spacing between tokens. Note that this task has been introduced before as the Denoising task (Jing et al. 2019).

## 2. Table extraction — Table 1, Selective Copying (PDF page 11)

### Source crop

![Table 1 cropped from PDF page 11](assets/page11-table1-selective-copying.jpg)

### Extracted table

| Model | Architecture | Layer | Accuracy |
|---|---|---|---:|
| S4 | No gate | S4 | 18.3 |
| — | No gate | S6 | **97.0** |
| H3 | H3 | S4 | 57.0 |
| Hyena | H3 | Hyena | 30.1 |
| — | H3 | S6 | **99.7** |
| — | Mamba | S4 | 56.4 |
| — | Mamba | Hyena | 28.4 |
| Mamba | Mamba | S6 | **99.8** |

## 3. Equation extraction — Zero-order hold discretization (PDF page 3, Equation 4)

### Source crop

![Equation 4 cropped from PDF page 3](assets/page3-equation4-discretization.jpg)

### Extracted equation

$$
\begin{aligned}
\overline{\boldsymbol{A}} &= \exp(\Delta\boldsymbol{A}) \\
\overline{\boldsymbol{B}} &= (\Delta\boldsymbol{A})^{-1} \\
&\quad \left(\exp(\Delta\boldsymbol{A}) - \boldsymbol{I}\right)\cdot\Delta\boldsymbol{B}
\end{aligned}
$$

<div align="right">(4)</div>

## Complete extracted output

The complete MinerU output for the 36-page paper—including the full Markdown document and its extracted image assets—is available in [`mamba-v2/`](mamba-v2/). Start with [the complete Markdown](mamba-v2/mamba-v2.md). The sanitized metadata and extraction report are also included. The original PDF is intentionally not redistributed.

**Attribution:** Gu, Albert, and Tri Dao. “Mamba: Linear-Time Sequence Modeling with Selective State Spaces.” arXiv:2312.00752v2 (2024). [Source paper](https://arxiv.org/abs/2312.00752v2), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Cropped images and extracted content are reproduced under that license.

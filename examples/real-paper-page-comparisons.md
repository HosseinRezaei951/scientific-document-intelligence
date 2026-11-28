# Real extraction samples

This example compares a cropped region from the source PDF with the corresponding text produced by this project's MinerU extraction.

**Paper:** Albert Gu and Tri Dao, *Mamba: Linear-Time Sequence Modeling with Selective State Spaces*, [arXiv:2312.00752v2](https://arxiv.org/abs/2312.00752v2). Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Selective Copying — page 10

### Source paragraph crop

The crop below is taken from page 10 of the paper and contains the paragraph represented in the extracted text.

![Cropped source paragraph from page 10](assets/mamba-page10-selective-copying-paragraph.jpg)

### Extracted text

> The Copying task is one of the most well-studied synthetic tasks for sequence modeling, originally designed to test the memorization abilities of recurrent models. As discussed in Section 3.1, LTI SSMs (linear recurrences and global convolutions) can easily solve this task by only keeping track of time instead of reasoning about the data; for example, by constructing a convolution kernel of exactly the right length (Figure 2). This was explicitly validated in earlier work on global convolutions (Romero et al. 2021). The Selective Copying task prevents this shortcut by randomizing the spacing between tokens. Note that this task has been introduced before as the Denoising task (Jing et al. 2019).

*Extracted from the actual run with MinerU 4.2.3. The original PDF is not redistributed in this repository; this image crop is included for the CC BY 4.0 paper with attribution.*

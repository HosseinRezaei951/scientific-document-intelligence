# A Small Demonstration of Structured Extraction

## Abstract

This fictional paper demonstrates how a PDF extraction workflow can preserve document structure, equations, tables, and figure references in Markdown. The content is original and created for this repository.

## 1. Method

The example pipeline contains three stages: input preparation, document parsing, and structured output. Each stage produces a small artifact that can be inspected independently.

The illustrative relationship is:

\[
z = f(x) + r
\]

where \(x\) is the input, \(f\) is a transformation, and \(r\) is a residual term.

![Illustrative three-stage workflow](assets/workflow.svg)

**Figure 1.** A fictional document-processing workflow.

| Stage | Input | Output |
|---|---|---|
| Prepare | PDF | Normalized pages |
| Parse | Page images | Text and layout |
| Export | Parsed content | Markdown and assets |

## 2. Summary

This small example illustrates Markdown headings, inline formatting, display-math, a table, and a local image reference. It is **not** an actual MinerU extraction or a quality benchmark.

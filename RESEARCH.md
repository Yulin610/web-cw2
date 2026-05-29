# Search Engine Algorithm Research and Implementation

## Overview

This document provides theoretical background and research references for the search engine algorithms implemented in this project, demonstrating understanding of modern Information Retrieval (IR) principles.

## 1. Inverted Index

### Theory

The inverted index is the fundamental data structure in modern search engines. It maps terms to the documents containing them, enabling efficient full-text search.

**Structure:**
```
{
  "term": {
    "document_id": {
      "frequency": int,
      "positions": [int, ...]
    }
  }
}
```

**Time Complexity:**
- Construction: O(N×M) where N = number of documents, M = average document length
- Lookup: O(1) for term access, O(D) to retrieve all documents containing a term

### References

1. **Zobel, J., & Moffat, A. (2006).** "Inverted files for text search engines." *ACM Computing Surveys*, 38(2), 6.
   - Comprehensive survey of inverted index structures and optimization techniques

2. **Witten, I. H., Moffat, A., & Bell, T. C. (1999).** *Managing Gigabytes: Compressing and Indexing Documents and Images.* Morgan Kaufmann.
   - Classic text on index compression and efficient storage

## 2. TF-IDF (Term Frequency-Inverse Document Frequency)

### Theory

TF-IDF is a numerical statistic that reflects how important a word is to a document in a collection. It combines two components:

**Term Frequency (TF):**
- Measures how frequently a term appears in a document
- Implementation: `TF = 1 + log₁₀(freq)` (logarithmic scaling)
- Rationale: Diminishing returns for repeated terms

**Inverse Document Frequency (IDF):**
- Measures how rare/common a term is across all documents
- Implementation: `IDF = log₁₀(N / df)` where N = total docs, df = docs containing term
- Rationale: Rare terms are more discriminative

**Combined Score:**
```
TF-IDF = (1 + log₁₀(tf)) × log₁₀(N / df) / √(doc_length)
```

Length normalization prevents bias toward longer documents.

### References

1. **Salton, G., & Buckley, C. (1988).** "Term-weighting approaches in automatic text retrieval." *Information Processing & Management*, 24(5), 513-523.
   - Seminal paper on TF-IDF weighting schemes

2. **Manning, C. D., Raghavan, P., & Schütze, H. (2008).** *Introduction to Information Retrieval.* Cambridge University Press.
   - Chapter 6: Scoring, term weighting, and the vector space model
   - Available online: https://nlp.stanford.edu/IR-book/

3. **Sparck Jones, K. (1972).** "A statistical interpretation of term specificity and its application in retrieval." *Journal of Documentation*, 28(1), 11-21.
   - Original IDF concept

## 3. Vector Space Model

### Theory

Documents and queries are represented as vectors in a high-dimensional space where each dimension corresponds to a term. Relevance is computed using cosine similarity.

**Cosine Similarity:**
```
similarity(q, d) = (q · d) / (|q| × |d|)
```

Our implementation approximates this by:
1. Computing TF-IDF scores for query terms in each document
2. Summing scores (dot product approximation)
3. Normalizing by document length (√doc_length)

### References

1. **Salton, G., Wong, A., & Yang, C. S. (1975).** "A vector space model for automatic indexing." *Communications of the ACM*, 18(11), 613-620.
   - Original vector space model paper

## 4. Phrase Search with Positional Index

### Theory

Positional indexes store the positions where each term appears in a document, enabling exact phrase matching.

**Algorithm:**
1. Find documents containing all query terms (AND operation)
2. For each candidate document, verify terms appear consecutively
3. Check if positions form an arithmetic sequence with difference 1

**Time Complexity:** O(Q×D×P) where:
- Q = phrase length
- D = documents containing all terms
- P = average positions per term

### References

1. **Manning et al. (2008).** *Introduction to Information Retrieval.* Chapter 2: The term vocabulary and postings lists.
   - Section 2.4: Positional postings and phrase queries

## 5. Spelling Correction with Edit Distance

### Theory

Levenshtein distance measures the minimum number of single-character edits (insertions, deletions, substitutions) needed to transform one string into another.

**Dynamic Programming Algorithm:**
```
dp[i][j] = min(
  dp[i-1][j] + 1,      // deletion
  dp[i][j-1] + 1,      // insertion
  dp[i-1][j-1] + cost  // substitution (cost=0 if chars match, 1 otherwise)
)
```

**Time Complexity:** O(m×n) where m, n are string lengths
**Space Optimization:** O(min(m,n)) using rolling array

### References

1. **Levenshtein, V. I. (1966).** "Binary codes capable of correcting deletions, insertions, and reversals." *Soviet Physics Doklady*, 10(8), 707-710.

2. **Damerau, F. J. (1964).** "A technique for computer detection and correction of spelling errors." *Communications of the ACM*, 7(3), 171-176.

3. **Norvig, P. (2007).** "How to Write a Spelling Corrector."
   - Available: http://norvig.com/spell-correct.html
   - Practical implementation guide

## 6. Modern Search Engine Architecture

### Industry Practices

**Google's PageRank (not implemented, but relevant):**
- Link analysis algorithm for web page ranking
- Considers both quantity and quality of links

**Elasticsearch/Lucene:**
- Industry-standard open-source search engine
- Uses BM25 ranking (improvement over TF-IDF)
- Distributed architecture for scalability

**BM25 (Best Matching 25):**
- Probabilistic ranking function
- Improvement over TF-IDF with better term saturation
- Formula: `BM25 = IDF × (tf × (k₁ + 1)) / (tf + k₁ × (1 - b + b × (|d| / avgdl)))`

### References

1. **Brin, S., & Page, L. (1998).** "The anatomy of a large-scale hypertextual web search engine." *Computer Networks and ISDN Systems*, 30(1-7), 107-117.
   - Original Google paper

2. **Robertson, S., & Zaragoza, H. (2009).** "The probabilistic relevance framework: BM25 and beyond." *Foundations and Trends in Information Retrieval*, 3(4), 333-389.
   - Comprehensive BM25 reference

3. **Gormley, C., & Tong, Z. (2015).** *Elasticsearch: The Definitive Guide.* O'Reilly Media.
   - Modern search engine implementation

## 7. Performance Optimization Techniques

### Implemented Optimizations

1. **Document Length Caching:** Pre-compute and cache document lengths to avoid recalculation during ranking
2. **Early Termination:** Return top-k results without sorting entire result set
3. **Set Intersection:** Use Python's built-in set operations for efficient AND queries

### Advanced Techniques (Not Implemented)

1. **Index Compression:** Reduce storage using variable-byte encoding, gamma codes
2. **Query Optimization:** Reorder query terms by increasing document frequency
3. **Caching:** Cache frequent queries and results
4. **Distributed Processing:** Shard index across multiple machines

### References

1. **Büttcher, S., Clarke, C. L., & Cormack, G. V. (2010).** *Information Retrieval: Implementing and Evaluating Search Engines.* MIT Press.
   - Comprehensive coverage of IR system implementation

2. **Baeza-Yates, R., & Ribeiro-Neto, B. (2011).** *Modern Information Retrieval: The Concepts and Technology behind Search* (2nd ed.). Addison-Wesley.
   - Standard IR textbook

## 8. Evaluation Metrics (Future Work)

Standard IR evaluation metrics include:

- **Precision:** Fraction of retrieved documents that are relevant
- **Recall:** Fraction of relevant documents that are retrieved
- **F1 Score:** Harmonic mean of precision and recall
- **Mean Average Precision (MAP):** Average precision across multiple queries
- **Normalized Discounted Cumulative Gain (NDCG):** Considers ranking quality

### References

1. **Järvelin, K., & Kekäläinen, J. (2002).** "Cumulative gain-based evaluation of IR techniques." *ACM Transactions on Information Systems*, 20(4), 422-446.
   - NDCG metric

## Conclusion

This search engine implements core IR algorithms based on established research:

1. **Inverted index** for efficient term lookup
2. **TF-IDF** for relevance ranking
3. **Positional index** for phrase search
4. **Levenshtein distance** for spelling correction

The implementation follows best practices from academic literature and industry standards, with documented time complexity analysis and performance benchmarking.

## Further Reading

- **ACM SIGIR Conference:** Premier conference for IR research
- **TREC (Text REtrieval Conference):** Standard IR evaluation benchmarks
- **arXiv cs.IR:** Recent IR research papers

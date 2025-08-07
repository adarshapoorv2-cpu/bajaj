"""
Vector store module for embedding generation and similarity search
"""

import os
import json
import logging
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
# Use a local TF‑IDF vectorizer instead of relying on external APIs for
# embedding generation.  This removes any dependency on Google Gemini or
# OpenAI and keeps the vectorization self‑contained within the
# application.
from sklearn.feature_extraction.text import TfidfVectorizer
import pickle
import tempfile

logger = logging.getLogger(__name__)

class VectorStore:
    """
    Handles document vectorization and similarity search using a local TF‑IDF model.

    The original implementation relied on Google’s Gemini API to generate
    embeddings, but this has been replaced with a scikit‑learn TF‑IDF
    vectorizer.  A TF‑IDF model is fitted on the accumulated document
    corpus whenever new chunks are added.  Embeddings for existing chunks
    are recalculated each time the corpus is updated.  This approach
    avoids external API calls and keeps the vector store purely local.
    """

    def __init__(self):
        # Initialize variables.  The vectorizer will be created upon the
        # first call to `_update_embeddings`.  Embeddings store numeric
        # vectors for each chunk corresponding to the texts in `self.chunks`.
        self.vectorizer: Optional[TfidfVectorizer] = None
        self.embeddings: List[List[float]] = []
        self.chunks: List[str] = []
        self.metadata: List[Dict[str, Any]] = []
        # Dimensionality of the embeddings will be determined after fitting
        self.dimension: int = 0
        # Name of the embedding model used for statistics and persistence
        self.model_name: str = "tfidf"
        
    def add_documents(self, processed_docs: List[Dict[str, Any]]) -> int:
        """
        Add processed documents to the vector store.

        Each processed document may contain multiple chunks.  For each chunk,
        we store the raw text and associated metadata.  After all new
        chunks are appended, the TF‑IDF vectorizer is refitted on the
        entire corpus to ensure a consistent feature space and the
        corresponding embeddings are updated.

        Args:
            processed_docs: List of processed documents with chunks

        Returns:
            Number of chunks added
        """
        total_added = 0

        for doc in processed_docs:
            doc_chunks = doc.get('chunks', [])

            for chunk in doc_chunks:
                try:
                    # Store the raw text for later vectorization
                    self.chunks.append(chunk['text'])

                    # Create metadata for the chunk
                    chunk_metadata = {
                        'source': doc['source'],
                        'file_type': doc['file_type'],
                        'chunk_id': chunk['id'],
                        'chunk_size': chunk['size'],
                        'start_pos': chunk.get('start_pos', 0)
                    }
                    self.metadata.append(chunk_metadata)

                    total_added += 1

                except Exception as e:
                    logger.error(f"Error processing chunk {chunk.get('id', 'unknown')} from {doc.get('source', 'unknown')}: {str(e)}")
                    continue

        # Refit vectorizer and update embeddings after adding new chunks
        try:
            self._update_embeddings()
        except Exception as e:
            logger.error(f"Error updating embeddings after adding documents: {str(e)}")

        logger.info(f"Added {total_added} chunks to vector store")
        return total_added
    
    def _generate_embedding(self, text: str) -> List[float]:
        """
        Generate an embedding for a piece of text using the TF‑IDF vectorizer.

        The embedding will have the same dimensionality as the vectorizer’s
        vocabulary.  If the vectorizer has not yet been fitted (which
        happens when no documents have been added), this method will fit
        the vectorizer on the current chunks (including the input text) and
        compute the corresponding embedding.  Fitting on the current
        corpus ensures consistent feature spaces across all embeddings.

        Args:
            text: Input text to embed
        Returns:
            Embedding vector as a list of floats
        """
        # If no vectorizer exists yet, build one on the current corpus plus
        # the new text.  This is a fallback path typically used only
        # before any documents have been added.  Fitting occurs in
        # `_update_embeddings` when documents are added.
        if self.vectorizer is None:
            self.vectorizer = TfidfVectorizer()
            corpus = self.chunks + [text]
            vectors = self.vectorizer.fit_transform(corpus)
            # After fitting, update existing embeddings for stored chunks
            if len(self.chunks) > 0:
                self.embeddings = vectors[:-1].toarray().tolist()
            self.dimension = len(self.vectorizer.get_feature_names_out())
            # Return the last vector (for the new text)
            return vectors[-1].toarray()[0].tolist()

        try:
            # Transform the text into the existing TF‑IDF space.  If new
            # vocabulary appears, the vectorizer’s dimensionality does not
            # change; unknown terms are ignored.
            vector = self.vectorizer.transform([text]).toarray()[0]
            return vector.tolist()
        except Exception as e:
            logger.error(f"Error generating embedding: {str(e)}")
            # Return zero vector as fallback; dimension may be zero
            return [0.0] * self.dimension
    
    def similarity_search(self, query: str, top_k: int = 5, threshold: float = 0.0) -> List[Dict[str, Any]]:
        """
        Perform a similarity search against the stored document chunks.

        A TF‑IDF vector is generated for the query using the fitted
        vectorizer, and cosine similarity is computed against each stored
        embedding.  Chunks with a similarity above the optional
        `threshold` are collected, ranked and returned.

        Args:
            query: Search query
            top_k: Number of top results to return
            threshold: Minimum similarity threshold (default 0.0 to include all)

        Returns:
            List of similar chunks with metadata and scores
        """
        # If there are no chunks, return an empty list
        if not self.chunks:
            logger.warning("No data in vector store for similarity search")
            return []

        # Ensure that the vectorizer is fitted and embeddings are up to date
        if self.vectorizer is None or not self.embeddings:
            self._update_embeddings()

        try:
            # Generate query embedding.  Unknown terms will be ignored by the
            # vectorizer; the resulting vector will have the same dimension
            # as the corpus embeddings.
            query_vec = self.vectorizer.transform([query]).toarray()[0]

            similarities: List[Dict[str, Any]] = []

            for i, doc_embedding in enumerate(self.embeddings):
                similarity = self._cosine_similarity(query_vec, doc_embedding)

                if similarity >= threshold:
                    similarities.append({
                        'index': i,
                        'similarity': similarity,
                        'text': self.chunks[i],
                        'metadata': self.metadata[i]
                    })

            # Sort by similarity descending and return top_k
            similarities.sort(key=lambda x: x['similarity'], reverse=True)
            return similarities[:top_k]

        except Exception as e:
            logger.error(f"Error in similarity search: {str(e)}")
            return []
    
    def _cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity between two vectors"""
        try:
            # Convert to numpy arrays for easier computation
            a = np.array(vec1)
            b = np.array(vec2)
            
            # Calculate cosine similarity
            dot_product = np.dot(a, b)
            norm_a = np.linalg.norm(a)
            norm_b = np.linalg.norm(b)
            
            if norm_a == 0 or norm_b == 0:
                return 0.0
            
            return dot_product / (norm_a * norm_b)
            
        except Exception as e:
            logger.error(f"Error calculating cosine similarity: {str(e)}")
            return 0.0
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about the vector store"""
        return {
            'total_chunks': len(self.chunks),
            'total_embeddings': len(self.embeddings),
            'embedding_dimension': self.dimension,
            'model_name': self.model_name,
            'sources': list(set([meta['source'] for meta in self.metadata]))
        }
    
    def save_to_file(self, file_path: str):
        """Save vector store to file"""
        try:
            data = {
                'embeddings': self.embeddings,
                'chunks': self.chunks,
                'metadata': self.metadata,
                'model_name': self.model_name,
                'dimension': self.dimension
            }
            
            with open(file_path, 'wb') as f:
                pickle.dump(data, f)
            
            logger.info(f"Vector store saved to {file_path}")
            
        except Exception as e:
            logger.error(f"Error saving vector store: {str(e)}")
    
    def load_from_file(self, file_path: str):
        """Load vector store from file"""
        try:
            with open(file_path, 'rb') as f:
                data = pickle.load(f)
            
            self.embeddings = data['embeddings']
            self.chunks = data['chunks']
            self.metadata = data['metadata']
            self.model_name = data['model_name']
            self.dimension = data['dimension']
            
            logger.info(f"Vector store loaded from {file_path}")
            
        except Exception as e:
            logger.error(f"Error loading vector store: {str(e)}")
    
    def clear(self):
        """Clear all data from vector store"""
        self.embeddings = []
        self.chunks = []
        self.metadata = []
        logger.info("Vector store cleared")

    def _update_embeddings(self) -> None:
        """
        Fit or refit the TF‑IDF vectorizer on the current corpus and update
        the stored embeddings accordingly.

        Every time new document chunks are added to the store, the
        vocabulary of the corpus may change.  This method ensures that
        embeddings for all stored chunks are computed in the same feature
        space.  The dimensionality is updated to reflect the size of the
        vocabulary.
        """
        # If no chunks are present, clear embeddings and vectorizer
        if not self.chunks:
            self.vectorizer = None
            self.embeddings = []
            self.dimension = 0
            return

        # Create a new vectorizer or reuse existing one
        self.vectorizer = TfidfVectorizer()
        # Fit on the entire corpus of chunk texts
        vectors = self.vectorizer.fit_transform(self.chunks)
        # Convert sparse matrix to dense list of lists
        self.embeddings = vectors.toarray().tolist()
        # Update dimensionality
        self.dimension = len(self.vectorizer.get_feature_names_out())


class ClauseMatching:
    """Advanced clause matching and scoring for retrieved chunks"""
    
    def __init__(self):
        # Previously, an OpenAI client was instantiated here.  Since the
        # system no longer relies on any external language model for
        # clause matching, this attribute has been removed.  All scoring
        # functions operate locally based on vector similarities and
        # heuristic metrics.
        pass
    
    def score_chunks(self, query: str, chunks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Score and rank chunks based on relevance to query
        
        Args:
            query: User query
            chunks: List of retrieved chunks
            
        Returns:
            Scored and ranked chunks
        """
        scored_chunks = []
        
        for chunk in chunks:
            try:
                # Calculate multiple scoring factors
                semantic_score = chunk.get('similarity', 0.0)
                keyword_score = self._keyword_matching_score(query, chunk['text'])
                length_score = self._length_score(chunk['text'])
                source_score = self._source_reliability_score(chunk['metadata'])
                
                # Combine scores with weights
                final_score = (
                    semantic_score * 0.5 +
                    keyword_score * 0.3 +
                    length_score * 0.1 +
                    source_score * 0.1
                )
                
                chunk['final_score'] = final_score
                chunk['scoring_details'] = {
                    'semantic': semantic_score,
                    'keyword': keyword_score,
                    'length': length_score,
                    'source': source_score
                }
                
                scored_chunks.append(chunk)
                
            except Exception as e:
                logger.error(f"Error scoring chunk: {str(e)}")
                chunk['final_score'] = chunk.get('similarity', 0.0)
                scored_chunks.append(chunk)
        
        # Sort by final score
        scored_chunks.sort(key=lambda x: x['final_score'], reverse=True)
        return scored_chunks
    
    def _keyword_matching_score(self, query: str, text: str) -> float:
        """Calculate keyword matching score"""
        try:
            query_words = set(query.lower().split())
            text_words = set(text.lower().split())
            
            if not query_words:
                return 0.0
            
            # Calculate Jaccard similarity
            intersection = query_words.intersection(text_words)
            union = query_words.union(text_words)
            
            return len(intersection) / len(union) if union else 0.0
            
        except Exception as e:
            logger.error(f"Error calculating keyword score: {str(e)}")
            return 0.0
    
    def _length_score(self, text: str) -> float:
        """Score based on text length (prefer moderate length)"""
        try:
            length = len(text.split())
            
            # Optimal length is around 100-300 words
            if 100 <= length <= 300:
                return 1.0
            elif 50 <= length < 100 or 300 < length <= 500:
                return 0.8
            elif 20 <= length < 50 or 500 < length <= 1000:
                return 0.6
            else:
                return 0.4
                
        except Exception as e:
            logger.error(f"Error calculating length score: {str(e)}")
            return 0.5
    
    def _source_reliability_score(self, metadata: Dict[str, Any]) -> float:
        """Score based on source reliability"""
        try:
            file_type = metadata.get('file_type', '').lower()
            
            # Prefer certain file types
            if file_type == 'pdf':
                return 1.0
            elif file_type in ['docx', 'doc']:
                return 0.9
            elif file_type == 'txt':
                return 0.7
            else:
                return 0.6
                
        except Exception as e:
            logger.error(f"Error calculating source score: {str(e)}")
            return 0.5


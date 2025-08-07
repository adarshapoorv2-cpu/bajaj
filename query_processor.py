"""
Query processing module for handling user queries and retrieving relevant information
"""

import logging
from typing import List, Dict, Any, Optional, Tuple
import re
from vector_store import VectorStore, ClauseMatching

logger = logging.getLogger(__name__)

class QueryProcessor:
    """Handles query processing and information retrieval"""
    
    def __init__(self, vector_store: VectorStore):
        self.vector_store = vector_store
        self.clause_matcher = ClauseMatching()
        self.query_cache = {}  # Simple cache for repeated queries
        
    def process_queries(self, queries: List[str], top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Process multiple queries and return relevant information for each
        
        Args:
            queries: List of user queries
            top_k: Number of top results per query
            
        Returns:
            List of query results with retrieved information
        """
        results = []
        
        for query in queries:
            try:
                result = self.process_single_query(query, top_k)
                results.append(result)
                
            except Exception as e:
                logger.error(f"Error processing query '{query}': {str(e)}")
                # Add error result
                results.append({
                    'query': query,
                    'error': str(e),
                    'retrieved_chunks': [],
                    'context': '',
                    'metadata': {}
                })
        
        return results
    
    def process_single_query(self, query: str, top_k: int = 5) -> Dict[str, Any]:
        """
        Process a single query and retrieve relevant information
        
        Args:
            query: User query
            top_k: Number of top results to retrieve
            
        Returns:
            Query result with retrieved information
        """
        # Check cache first
        cache_key = f"{query}_{top_k}"
        if cache_key in self.query_cache:
            logger.debug(f"Returning cached result for query: {query}")
            return self.query_cache[cache_key]
        
        # Preprocess the query
        processed_query = self._preprocess_query(query)
        
        # Perform similarity search
        similar_chunks = self.vector_store.similarity_search(
            processed_query, 
            top_k=top_k * 2,  # Get more candidates for better filtering
            threshold=0.1  # Lower threshold to get more results
        )
        
        # Apply advanced clause matching and scoring
        scored_chunks = self.clause_matcher.score_chunks(processed_query, similar_chunks)
        
        # Select top results
        final_chunks = scored_chunks[:top_k]
        
        # Create context from retrieved chunks
        context = self._create_context(final_chunks)
        
        # Extract metadata
        metadata = self._extract_metadata(final_chunks)
        
        # Create result
        result = {
            'query': query,
            'processed_query': processed_query,
            'retrieved_chunks': final_chunks,
            'context': context,
            'metadata': metadata,
            'retrieval_stats': {
                'total_candidates': len(similar_chunks),
                'final_results': len(final_chunks),
                'avg_similarity': sum(chunk.get('similarity', 0) for chunk in final_chunks) / len(final_chunks) if final_chunks else 0,
                'sources': list(set(chunk['metadata']['source'] for chunk in final_chunks))
            }
        }
        
        # Cache the result
        self.query_cache[cache_key] = result
        
        logger.info(f"Processed query: '{query}' - Retrieved {len(final_chunks)} chunks")
        return result
    
    def _preprocess_query(self, query: str) -> str:
        """
        Preprocess query to improve retrieval
        
        Args:
            query: Raw user query
            
        Returns:
            Processed query
        """
        # Convert to lowercase
        processed = query.lower().strip()
        
        # Remove extra whitespace
        processed = re.sub(r'\s+', ' ', processed)
        
        # Remove special characters but keep important punctuation
        processed = re.sub(r'[^\w\s\?\!\.\,\-]', '', processed)
        
        # Expand common abbreviations
        abbreviations = {
            'ai': 'artificial intelligence',
            'ml': 'machine learning',
            'nlp': 'natural language processing',
            'api': 'application programming interface',
            'ui': 'user interface',
            'ux': 'user experience',
            'knee': 'knee surgery orthopedic',
            'surgery': 'surgical procedure operation',
            'policy': 'insurance policy coverage',
            'claim': 'insurance claim coverage',
            'coverage': 'insurance coverage benefits'
        }
        
        words = processed.split()
        expanded_words = []
        for word in words:
            if word in abbreviations:
                expanded_words.append(abbreviations[word])
            else:
                expanded_words.append(word)
        
        processed = ' '.join(expanded_words)
        
        # Extract key terms and concepts
        processed = self._extract_key_concepts(processed)
        
        return processed
    
    def _extract_key_concepts(self, query: str) -> str:
        """Extract key concepts from the query"""
        # Simple keyword extraction - in production, could use more sophisticated NLP
        
        # Define important concept patterns
        concept_patterns = [
            r'\b(what|how|why|when|where|who)\b',  # Question words
            r'\b(explain|describe|define|compare|analyze)\b',  # Action words
            r'\b(policy|contract|agreement|clause|term)\b',  # Legal terms
            r'\b(insurance|coverage|claim|premium|deductible)\b',  # Insurance terms
            r'\b(compliance|regulation|requirement|standard)\b',  # Compliance terms
        ]
        
        # Extract concepts
        concepts = []
        for pattern in concept_patterns:
            matches = re.findall(pattern, query, re.IGNORECASE)
            concepts.extend(matches)
        
        # If we found concepts, emphasize them in the query
        if concepts:
            emphasized_query = query
            for concept in set(concepts):
                emphasized_query = emphasized_query.replace(concept, f"{concept} {concept}")
            return emphasized_query
        
        return query
    
    def _create_context(self, chunks: List[Dict[str, Any]]) -> str:
        """
        Create context string from retrieved chunks
        
        Args:
            chunks: List of retrieved chunks
            
        Returns:
            Combined context string
        """
        if not chunks:
            return ""
        
        context_parts = []
        
        for i, chunk in enumerate(chunks):
            # Add source information
            source = chunk['metadata']['source']
            source_name = source.split('/')[-1] if '/' in source else source
            
            # Format chunk with source
            chunk_text = chunk['text'].strip()
            context_part = f"[Source {i+1}: {source_name}]\n{chunk_text}\n"
            
            context_parts.append(context_part)
        
        return "\n".join(context_parts)
    
    def _extract_metadata(self, chunks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Extract metadata from retrieved chunks
        
        Args:
            chunks: List of retrieved chunks
            
        Returns:
            Combined metadata
        """
        if not chunks:
            return {}
        
        sources = []
        file_types = set()
        total_chunks = len(chunks)
        
        for chunk in chunks:
            metadata = chunk['metadata']
            sources.append({
                'source': metadata['source'],
                'file_type': metadata['file_type'],
                'chunk_id': metadata['chunk_id'],
                'similarity': chunk.get('similarity', 0),
                'final_score': chunk.get('final_score', 0)
            })
            file_types.add(metadata['file_type'])
        
        return {
            'sources': sources,
            'file_types': list(file_types),
            'total_chunks': total_chunks,
            'unique_sources': len(set(s['source'] for s in sources))
        }
    
    def get_query_suggestions(self, partial_query: str) -> List[str]:
        """
        Generate query suggestions based on partial input
        
        Args:
            partial_query: Partial user query
            
        Returns:
            List of suggested queries
        """
        suggestions = []
        
        # Common query patterns for different domains
        patterns = {
            'insurance': [
                "What does my insurance policy cover?",
                "How do I file a claim?",
                "What is my deductible?",
                "What are the exclusions in my policy?"
            ],
            'legal': [
                "What are the terms of this contract?",
                "What are my obligations under this agreement?",
                "What happens if I breach this contract?",
                "What are the termination clauses?"
            ],
            'hr': [
                "What is the company policy on remote work?",
                "What are the vacation policies?",
                "What benefits am I entitled to?",
                "What is the disciplinary process?"
            ],
            'compliance': [
                "What are the regulatory requirements?",
                "What compliance standards must we follow?",
                "What are the reporting obligations?",
                "What are the penalties for non-compliance?"
            ]
        }
        
        # Match partial query to domain
        partial_lower = partial_query.lower()
        
        for domain, domain_patterns in patterns.items():
            if any(keyword in partial_lower for keyword in [domain, domain.replace('_', ' ')]):
                suggestions.extend(domain_patterns[:3])  # Add top 3 suggestions
        
        # If no domain match, provide general suggestions
        if not suggestions:
            suggestions = [
                "What is the main purpose of this document?",
                "Can you explain the key terms and conditions?",
                "What are the important dates and deadlines?",
                "What are my rights and responsibilities?"
            ]
        
        return suggestions[:5]  # Return top 5 suggestions
    
    def clear_cache(self):
        """Clear the query cache"""
        self.query_cache.clear()
        logger.info("Query cache cleared")
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        return {
            'cached_queries': len(self.query_cache),
            'cache_keys': list(self.query_cache.keys())
        }


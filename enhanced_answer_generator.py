"""
Enhanced Answer generation module with improved formatting and comprehensive responses
"""

import logging
from typing import List, Dict, Any, Optional, Tuple
import json
import re
import os
import requests

logger = logging.getLogger(__name__)

class EnhancedAnswerGenerator:
    """
    Enhanced answer generator with better formatting and more comprehensive responses
    """

    def __init__(self, model_name: str = "deepseek/deepseek-r1-0528:free", temperature: float = 0.3):
        self.model_name = model_name
        self.temperature = temperature
        self.max_tokens = 1500
        
    def generate_answers(self, query_results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Generate answers for multiple queries
        
        Args:
            query_results: List of query results from QueryProcessor
            
        Returns:
            List of generated answers with reasoning
        """
        answers = []
        
        for query_result in query_results:
            try:
                answer = self.generate_single_answer(query_result)
                answers.append(answer)
                
            except Exception as e:
                logger.error(f"Error generating answer for query '{query_result.get('query', 'unknown')}': {str(e)}")
                # Create error answer
                answers.append({
                    'question': query_result.get('query', 'unknown'),
                    'answer': f"I apologize, but I encountered an error while processing your question: {str(e)}",
                    'confidence': 0.0,
                    'sources': [],
                    'reasoning': f"Error occurred during answer generation: {str(e)}"
                })
        
        return answers
    
    def generate_single_answer(self, query_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate answer for a single query
        
        Args:
            query_result: Query result from QueryProcessor
            
        Returns:
            Generated answer with metadata
        """
        query = query_result['query']
        context = query_result['context']
        metadata = query_result['metadata']
        
        # Check if we have sufficient context
        if not context.strip():
            return {
                'question': query,
                'answer': "I don't have enough relevant information in the provided documents to answer your question. Please ensure that the relevant documents have been uploaded and try rephrasing your question.",
                'confidence': 0.0,
                'sources': [],
                'reasoning': "No relevant context found in the document corpus."
            }
        
        # Generate answer using enhanced logic
        answer_response = self._generate_enhanced_answer(query, context)
        
        # Extract sources from metadata
        sources = self._extract_source_references(metadata)
        
        # Calculate confidence score
        confidence = self._calculate_confidence(query_result, answer_response)
        
        return {
            'question': query,
            'answer': answer_response['answer'],
            'confidence': confidence,
            'sources': sources,
            'reasoning': answer_response['reasoning']
        }
    
    def _generate_enhanced_answer(self, query: str, context: str) -> Dict[str, str]:
        """
        Generate enhanced answer with better formatting and comprehensive responses
        
        Args:
            query: User query
            context: Retrieved context
            
        Returns:
            Generated answer with reasoning
        """
        # Try OpenAI API first
        try:
            api_key = os.getenv("OPENAI_API_KEY")
            if api_key:
                return self._call_openai_api(query, context, api_key)
        except Exception as e:
            logger.warning(f"OpenAI API failed: {str(e)}")
        
        # Enhanced rule-based answer generation
        return self._generate_enhanced_rule_based_answer(query, context)
    
    def _call_openai_api(self, query: str, context: str, api_key: str) -> Dict[str, str]:
        """Call OpenAI API with enhanced prompts"""
        system_prompt = self._create_enhanced_system_prompt()
        user_prompt = self._create_enhanced_user_prompt(query, context)

        url = "https://api.openai.com/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": self.model_name,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": self.temperature,
            "max_tokens": self.max_tokens
        }

        response = requests.post(url, headers=headers, json=payload, timeout=60)
        response.raise_for_status()
        data = response.json()
        choices = data.get("choices", [])
        if not choices:
            raise Exception("No choices returned from OpenAI API")
        message = choices[0].get("message", {})
        content = message.get("content", "")
        
        # Parse the response
        return self._parse_llm_response(content)
    
    def _generate_enhanced_rule_based_answer(self, query: str, context: str) -> Dict[str, str]:
        """Generate enhanced rule-based answer with better formatting"""
        if not context.strip():
            return {
                "answer": "I don't have enough relevant information in the provided documents to answer your question.",
                "reasoning": "No relevant context found in the document corpus."
            }
        
        # Extract key information from context
        context_lower = context.lower()
        query_lower = query.lower()
        
        # Clean and format context
        formatted_context = self._format_context(context)
        
        # Enhanced insurance-specific rules
        if any(term in query_lower for term in ["surgery", "surgical", "operation"]):
            return self._handle_surgery_query(query_lower, context_lower, formatted_context)
        
        elif any(term in query_lower for term in ["knee", "orthopedic", "joint"]):
            return self._handle_knee_query(query_lower, context_lower, formatted_context)
        
        elif any(term in query_lower for term in ["waiting", "period", "pre-existing", "ped"]):
            return self._handle_waiting_period_query(query_lower, context_lower, formatted_context)
        
        elif any(term in query_lower for term in ["exclusion", "exclude", "not covered"]):
            return self._handle_exclusion_query(query_lower, context_lower, formatted_context)
        
        elif any(term in query_lower for term in ["preamble", "introduction", "overview"]):
            return self._handle_preamble_query(query_lower, context_lower, formatted_context)
        
        elif any(term in query_lower for term in ["coverage", "covered", "benefit", "claim"]):
            return self._handle_coverage_query(query_lower, context_lower, formatted_context)
        
        else:
            # Generic enhanced answer
            return self._handle_generic_query(query, formatted_context)
    
    def _format_context(self, context: str) -> str:
        """Format context for better readability"""
        # Remove excessive whitespace
        formatted = re.sub(r'\s+', ' ', context)
        
        # Clean up source markers
        formatted = re.sub(r'\[Source \d+: [^\]]+\]', '', formatted)
        
        # Split into sentences and clean
        sentences = [s.strip() for s in formatted.split('.') if s.strip()]
        
        # Take the most relevant sentences (first 5)
        relevant_sentences = sentences[:5]
        
        return '. '.join(relevant_sentences) + '.'
    
    def _handle_surgery_query(self, query_lower: str, context_lower: str, formatted_context: str) -> Dict[str, str]:
        """Handle surgery-related queries"""
        if any(term in context_lower for term in ["surgery", "surgical", "operation", "procedure"]):
            if any(term in query_lower for term in ["covered", "coverage"]):
                if any(term in context_lower for term in ["covered", "coverage", "benefit", "pay"]):
                    answer = f"**Surgical Coverage Information:**\n\nBased on the policy documents, surgical procedures are covered under this insurance policy. Here are the key details:\n\n{formatted_context}\n\n**Important Notes:**\n- Coverage is subject to policy terms and conditions\n- Pre-authorization may be required for certain procedures\n- Waiting periods may apply for specific conditions\n- Please refer to the complete policy document for detailed coverage information"
                    reasoning = "Found specific information about surgical procedure coverage in the policy documents, including terms and conditions."
                else:
                    answer = f"**Surgical Procedure Information:**\n\nThe policy documents mention surgical procedures with the following details:\n\n{formatted_context}\n\n**Recommendation:** Please review the specific policy terms and contact your insurance provider for detailed coverage confirmation."
                    reasoning = "Found references to surgical procedures in the policy, but specific coverage details require further review."
            else:
                answer = f"**Surgical Procedure Information:**\n\nThe policy documents contain information about surgical procedures:\n\n{formatted_context}\n\n**For specific coverage details:** Please refer to the policy sections on benefits and coverage."
                reasoning = "Found relevant information about surgical procedures in the policy documents."
        else:
            answer = "I could not find specific information about surgical procedures in the provided policy documents. Please ensure the relevant policy sections have been uploaded or contact your insurance provider directly."
            reasoning = "No clear references to surgical procedures found in the retrieved context."
        
        return {"answer": answer, "reasoning": reasoning}
    
    def _handle_knee_query(self, query_lower: str, context_lower: str, formatted_context: str) -> Dict[str, str]:
        """Handle knee-related queries"""
        if any(term in context_lower for term in ["knee", "orthopedic", "joint", "bone", "surgery"]):
            answer = f"**Orthopedic/Knee Treatment Information:**\n\nThe policy documents contain information related to orthopedic treatments:\n\n{formatted_context}\n\n**Coverage Notes:**\n- Knee-related procedures may be covered depending on policy terms\n- Medical necessity requirements may apply\n- Pre-authorization might be required\n- Waiting periods may apply for certain conditions"
            reasoning = "Found references to orthopedic or joint-related treatments in the policy documents."
        else:
            answer = "I could not find specific information about knee treatments in the provided policy documents. For orthopedic coverage details, please refer to the surgical benefits section or contact your insurance provider."
            reasoning = "No specific references to knee treatments found in the retrieved context."
        
        return {"answer": answer, "reasoning": reasoning}
    
    def _handle_waiting_period_query(self, query_lower: str, context_lower: str, formatted_context: str) -> Dict[str, str]:
        """Handle waiting period queries"""
        if any(term in context_lower for term in ["waiting", "period", "months", "pre-existing", "ped"]):
            # Extract specific waiting periods
            waiting_info = []
            if "36 months" in context_lower or "36" in context_lower:
                waiting_info.append("• **Pre-existing diseases:** 36 months")
            if "24 months" in context_lower or "24" in context_lower:
                waiting_info.append("• **Specified diseases/procedures:** 24 months")
            if "30 days" in context_lower:
                waiting_info.append("• **Initial waiting period:** 30 days")
            
            waiting_text = "\n".join(waiting_info) if waiting_info else "Please refer to the policy document for specific waiting periods."
            
            answer = f"**Waiting Period Information:**\n\n{waiting_text}\n\n**Policy Details:**\n{formatted_context}\n\n**Important Notes:**\n- Waiting periods may be reduced if you have prior continuous coverage\n- Accidents are typically exempt from waiting periods\n- Contact your insurer for specific clarifications"
            reasoning = "Found specific waiting period information in the policy documents."
        else:
            answer = "I could not find specific waiting period information in the provided policy documents. Please refer to the policy exclusions and conditions section."
            reasoning = "No clear waiting period information found in the retrieved context."
        
        return {"answer": answer, "reasoning": reasoning}
    
    def _handle_exclusion_query(self, query_lower: str, context_lower: str, formatted_context: str) -> Dict[str, str]:
        """Handle exclusion queries"""
        if any(term in context_lower for term in ["exclusion", "exclude", "not covered", "limitation"]):
            answer = f"**Policy Exclusions Information:**\n\nThe policy documents contain the following exclusion-related information:\n\n{formatted_context}\n\n**Common Exclusions May Include:**\n- Pre-existing diseases (subject to waiting periods)\n- Specific diseases/procedures (subject to waiting periods)\n- Treatments not requiring hospitalization\n- Cosmetic procedures\n- Experimental treatments\n\n**Recommendation:** Please refer to the complete exclusions section in your policy document for comprehensive details."
            reasoning = "Found exclusion-related information in the policy documents."
        else:
            answer = "I could not find specific exclusion information in the provided context. Please refer to the 'Exclusions' section of your policy document for comprehensive details about what is not covered."
            reasoning = "No specific exclusion information found in the retrieved context."
        
        return {"answer": answer, "reasoning": reasoning}
    
    def _handle_preamble_query(self, query_lower: str, context_lower: str, formatted_context: str) -> Dict[str, str]:
        """Handle preamble queries"""
        if any(term in context_lower for term in ["preamble", "whereas", "insured", "company", "policy"]):
            answer = f"**Policy Preamble:**\n\nThe preamble establishes the foundation of the insurance contract. Here are the key details:\n\n{formatted_context}\n\n**Key Elements of the Preamble:**\n- Identifies the parties (Insured and Insurance Company)\n- References the proposal and application\n- Establishes the contractual basis\n- Confirms premium payment\n- Sets out the company's agreement to provide coverage\n\n**Legal Significance:** The preamble forms the legal foundation of your insurance contract and establishes the mutual obligations between you and the insurance company."
            reasoning = "Found preamble information in the policy documents and provided comprehensive explanation."
        else:
            answer = "I could not find the preamble section in the provided context. The preamble typically appears at the beginning of the policy document and establishes the contractual foundation."
            reasoning = "No preamble information found in the retrieved context."
        
        return {"answer": answer, "reasoning": reasoning}
    
    def _handle_coverage_query(self, query_lower: str, context_lower: str, formatted_context: str) -> Dict[str, str]:
        """Handle general coverage queries"""
        if any(term in context_lower for term in ["covered", "coverage", "benefit", "pay", "claim"]):
            answer = f"**Coverage Information:**\n\nBased on the policy documents, here are the coverage details:\n\n{formatted_context}\n\n**General Coverage Features:**\n- Subject to policy terms and conditions\n- Sum insured limits apply\n- Pre-authorization may be required for certain treatments\n- Deductibles and co-payments may apply\n\n**For Specific Coverage:** Please refer to the Table of Benefits in your policy document or contact customer service."
            reasoning = "Found general coverage information in the policy documents."
        else:
            answer = "Please refer to the specific policy sections for detailed coverage information. The Table of Benefits section will provide comprehensive coverage details."
            reasoning = "General policy information found, but specific coverage details need review."
        
        return {"answer": answer, "reasoning": reasoning}
    
    def _handle_generic_query(self, query: str, formatted_context: str) -> Dict[str, str]:
        """Handle generic queries"""
        answer = f"**Information from Policy Documents:**\n\n{formatted_context}\n\n**For More Details:** Please refer to the complete policy terms and conditions or contact your insurance provider for specific clarifications related to: *{query}*"
        reasoning = "Provided relevant information extracted from the policy documents with general guidance."
        
        return {"answer": answer, "reasoning": reasoning}
    
    def _create_enhanced_system_prompt(self) -> str:
        """Create enhanced system prompt for the LLM"""
        return """You are an expert insurance document analyst specializing in policy interpretation and customer service. Your role is to provide clear, accurate, and helpful responses based on insurance policy documents.

**Your Expertise:**
- Insurance policy interpretation
- Claims and coverage analysis
- Regulatory compliance
- Customer service excellence

**Response Guidelines:**
1. **Accuracy First:** Only use information from the provided context
2. **Clear Structure:** Use headers, bullet points, and formatting for readability
3. **Comprehensive:** Provide complete answers with relevant details
4. **Professional:** Use appropriate insurance terminology
5. **Helpful:** Include practical guidance and next steps
6. **Transparent:** Clearly state limitations or uncertainties

**Response Format:**
```json
{
    "answer": "Well-formatted, comprehensive answer with proper structure and helpful details",
    "reasoning": "Clear explanation of how you arrived at the answer, including specific references to the context"
}
```

**Important:**
- Never make assumptions beyond the provided context
- If information is incomplete, clearly state this and suggest alternatives
- Use professional but accessible language
- Include relevant warnings or important notes
- Provide actionable guidance when possible"""
    
    def _create_enhanced_user_prompt(self, query: str, context: str) -> str:
        """Create enhanced user prompt with query and context"""
        return f"""**Customer Query:** {query}

**Policy Document Context:**
{context}

**Instructions:**
Please analyze the provided policy context and provide a comprehensive, well-formatted response to the customer query. Include:

1. Direct answer to the question
2. Relevant policy details
3. Important notes or warnings
4. Practical guidance or next steps
5. Clear reasoning for your response

Format your response as JSON with "answer" and "reasoning" fields. Make the answer customer-friendly while maintaining accuracy and completeness."""
    
    def _parse_llm_response(self, response: str) -> Dict[str, str]:
        """Parse LLM response to extract answer and reasoning"""
        try:
            # Try to parse as JSON first
            if response.strip().startswith('{') and response.strip().endswith('}'):
                parsed = json.loads(response)
                return {
                    'answer': parsed.get('answer', ''),
                    'reasoning': parsed.get('reasoning', '')
                }
        except json.JSONDecodeError:
            pass
        
        # If JSON parsing fails, try to extract answer and reasoning manually
        answer = ""
        reasoning = ""
        
        # Look for JSON-like structure in the response
        json_match = re.search(r'\{[^}]*"answer"[^}]*\}', response, re.DOTALL)
        if json_match:
            try:
                parsed = json.loads(json_match.group())
                return {
                    'answer': parsed.get('answer', ''),
                    'reasoning': parsed.get('reasoning', '')
                }
            except json.JSONDecodeError:
                pass
        
        # Fallback: treat entire response as answer
        return {
            'answer': response.strip(),
            'reasoning': "Answer generated from comprehensive document analysis."
        }
    
    def _extract_source_references(self, metadata: Dict[str, Any]) -> List[str]:
        """Extract source references from metadata"""
        sources = []
        
        if 'sources' in metadata:
            for source_info in metadata['sources']:
                source_name = source_info['source']
                # Clean up source name
                if '/' in source_name:
                    source_name = source_name.split('/')[-1]
                
                sources.append(source_name)
        
        # Remove duplicates while preserving order
        unique_sources = []
        seen = set()
        for source in sources:
            if source not in seen:
                unique_sources.append(source)
                seen.add(source)
        
        return unique_sources
    
    def _calculate_confidence(self, query_result: Dict[str, Any], parsed_response: Dict[str, str]) -> float:
        """Calculate confidence score for the answer"""
        try:
            # Base confidence from retrieval quality
            retrieval_stats = query_result.get('retrieval_stats', {})
            avg_similarity = retrieval_stats.get('avg_similarity', 0)
            num_results = retrieval_stats.get('final_results', 0)
            
            # Start with similarity score
            confidence = avg_similarity
            
            # Adjust based on number of supporting documents
            if num_results >= 3:
                confidence += 0.15
            elif num_results >= 2:
                confidence += 0.10
            elif num_results >= 1:
                confidence += 0.05
            
            # Adjust based on answer quality
            answer_length = len(parsed_response.get('answer', ''))
            if answer_length > 200:
                confidence += 0.10
            elif answer_length > 100:
                confidence += 0.05
            
            # Ensure confidence is between 0 and 1
            confidence = max(0.0, min(1.0, confidence))
            
            return confidence
            
        except Exception as e:
            logger.error(f"Error calculating confidence: {str(e)}")
            return 0.5


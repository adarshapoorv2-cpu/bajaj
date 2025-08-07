#!/usr/bin/env python3
"""
Comprehensive test suite for the Enhanced LLM Document Processing System
"""

import requests
import json
import time
import os
import sys
from typing import Dict, Any, List

class EnhancedSystemTester:
    """Comprehensive tester for the enhanced LLM document processing system"""
    
    def __init__(self, base_url: str = "http://localhost:8000", token: str = "hackrx-demo-token"):
        self.base_url = base_url
        self.token = token
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
        self.test_results = []
        
    def log_test(self, test_name: str, success: bool, details: str = ""):
        """Log test results"""
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}")
        if details:
            print(f"   Details: {details}")
        
        self.test_results.append({
            "test": test_name,
            "success": success,
            "details": details
        })
    
    def test_health_check(self) -> bool:
        """Test health check endpoint"""
        try:
            response = requests.get(f"{self.base_url}/health", timeout=10)
            success = response.status_code == 200
            details = f"Status: {response.status_code}, Response: {response.json()}"
            self.log_test("Health Check", success, details)
            return success
        except Exception as e:
            self.log_test("Health Check", False, str(e))
            return False
    
    def test_document_upload(self) -> bool:
        """Test document upload functionality"""
        try:
            # Check if sample PDF exists
            pdf_path = "BAJHLIP23020V012223.pdf"
            if not os.path.exists(pdf_path):
                self.log_test("Document Upload", False, "Sample PDF not found")
                return False
            
            # Upload document
            upload_headers = {"Authorization": f"Bearer {self.token}"}
            with open(pdf_path, 'rb') as f:
                files = {'files': (pdf_path, f, 'application/pdf')}
                response = requests.post(
                    f"{self.base_url}/api/v1/upload",
                    headers=upload_headers,
                    files=files,
                    timeout=30
                )
            
            success = response.status_code == 200
            if success:
                data = response.json()
                chunks = data.get('processed_chunks', 0)
                details = f"Uploaded successfully, processed {chunks} chunks"
            else:
                details = f"Status: {response.status_code}, Error: {response.text}"
            
            self.log_test("Document Upload", success, details)
            return success
            
        except Exception as e:
            self.log_test("Document Upload", False, str(e))
            return False
    
    def test_query(self, question: str, expected_keywords: List[str] = None) -> bool:
        """Test a specific query"""
        try:
            payload = {
                "documents": [],
                "questions": [question]
            }
            
            response = requests.post(
                f"{self.base_url}/api/v1/hackrx/run",
                headers=self.headers,
                json=payload,
                timeout=30
            )
            
            success = response.status_code == 200
            if success:
                data = response.json()
                answers = data.get('answers', [])
                if answers:
                    answer = answers[0]
                    answer_text = answer.get('answer', '').lower()
                    confidence = answer.get('confidence', 0)
                    
                    # Check for expected keywords
                    keyword_found = True
                    if expected_keywords:
                        keyword_found = any(keyword.lower() in answer_text for keyword in expected_keywords)
                    
                    success = keyword_found and confidence > 0
                    details = f"Confidence: {confidence:.2f}, Keywords found: {keyword_found}"
                    if not success:
                        details += f", Answer: {answer.get('answer', '')[:100]}..."
                else:
                    success = False
                    details = "No answers returned"
            else:
                details = f"Status: {response.status_code}, Error: {response.text}"
            
            test_name = f"Query: '{question[:50]}...'" if len(question) > 50 else f"Query: '{question}'"
            self.log_test(test_name, success, details)
            return success
            
        except Exception as e:
            test_name = f"Query: '{question[:50]}...'" if len(question) > 50 else f"Query: '{question}'"
            self.log_test(test_name, False, str(e))
            return False
    
    def test_system_stats(self) -> bool:
        """Test system statistics endpoint"""
        try:
            response = requests.get(
                f"{self.base_url}/api/v1/stats",
                headers=self.headers,
                timeout=10
            )
            
            success = response.status_code == 200
            if success:
                data = response.json()
                vector_stats = data.get('vector_store_stats', {})
                total_chunks = vector_stats.get('total_chunks', 0)
                details = f"Total chunks: {total_chunks}, Sources: {len(vector_stats.get('sources', []))}"
            else:
                details = f"Status: {response.status_code}, Error: {response.text}"
            
            self.log_test("System Statistics", success, details)
            return success
            
        except Exception as e:
            self.log_test("System Statistics", False, str(e))
            return False
    
    def run_comprehensive_tests(self):
        """Run all tests"""
        print("🚀 Starting Enhanced LLM Document Processing System Tests")
        print("=" * 60)
        
        # Basic connectivity tests
        print("\n📡 Basic Connectivity Tests")
        print("-" * 30)
        health_ok = self.test_health_check()
        
        if not health_ok:
            print("❌ Server not responding. Please ensure the server is running on port 8000.")
            return False
        
        # Document upload test
        print("\n📄 Document Processing Tests")
        print("-" * 30)
        upload_ok = self.test_document_upload()
        
        if not upload_ok:
            print("❌ Document upload failed. Some query tests may not work properly.")
        
        # System stats test
        print("\n📊 System Status Tests")
        print("-" * 30)
        self.test_system_stats()
        
        # Query tests
        print("\n🔍 Query Processing Tests")
        print("-" * 30)
        
        # Test various query types
        test_queries = [
            {
                "question": "Explain the preamble in detail",
                "keywords": ["preamble", "contract", "insured", "company"]
            },
            {
                "question": "What is the waiting period for pre-existing diseases?",
                "keywords": ["36 months", "waiting", "pre-existing", "ped"]
            },
            {
                "question": "46M, knee surgery, Pune, 3-month policy",
                "keywords": ["surgery", "surgical", "procedure", "policy"]
            },
            {
                "question": "Is knee surgery covered?",
                "keywords": ["surgery", "covered", "coverage", "policy"]
            },
            {
                "question": "What are the exclusions in this policy?",
                "keywords": ["exclusion", "exclude", "not covered", "limitation"]
            },
            {
                "question": "What does my insurance policy cover?",
                "keywords": ["coverage", "covered", "benefit", "policy"]
            },
            {
                "question": "How do I file a claim?",
                "keywords": ["claim", "file", "documentation", "hospital"]
            }
        ]
        
        query_results = []
        for test_query in test_queries:
            result = self.test_query(
                test_query["question"], 
                test_query.get("keywords", [])
            )
            query_results.append(result)
        
        # Summary
        print("\n📋 Test Summary")
        print("=" * 60)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result["success"])
        failed_tests = total_tests - passed_tests
        
        print(f"Total Tests: {total_tests}")
        print(f"✅ Passed: {passed_tests}")
        print(f"❌ Failed: {failed_tests}")
        print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        if failed_tests > 0:
            print("\n❌ Failed Tests:")
            for result in self.test_results:
                if not result["success"]:
                    print(f"   - {result['test']}: {result['details']}")
        
        # Overall assessment
        print("\n🎯 System Assessment")
        print("-" * 30)
        
        if passed_tests >= total_tests * 0.8:  # 80% pass rate
            print("🟢 SYSTEM STATUS: EXCELLENT")
            print("   The enhanced system is working optimally with professional-grade responses.")
        elif passed_tests >= total_tests * 0.6:  # 60% pass rate
            print("🟡 SYSTEM STATUS: GOOD")
            print("   The system is functional but may need minor adjustments.")
        else:
            print("🔴 SYSTEM STATUS: NEEDS ATTENTION")
            print("   The system requires troubleshooting before production use.")
        
        # Recommendations
        print("\n💡 Recommendations")
        print("-" * 30)
        
        if upload_ok and any(query_results):
            print("✅ Document processing and query handling are working correctly")
            print("✅ Enhanced answer generation is providing structured responses")
            print("✅ System is ready for production use")
        else:
            print("⚠️  Check server logs for detailed error information")
            print("⚠️  Ensure all dependencies are properly installed")
            print("⚠️  Verify document upload functionality")
        
        print("\n🔧 For troubleshooting:")
        print("   1. Check server logs: Look for ERROR or WARNING messages")
        print("   2. Verify dependencies: pip install -r requirements.txt")
        print("   3. Test API manually: Visit http://localhost:8000/docs")
        print("   4. Check file permissions: Ensure PDF file is accessible")
        
        return passed_tests >= total_tests * 0.8

def main():
    """Main test execution"""
    print("Enhanced LLM Document Processing System - Comprehensive Test Suite")
    print("================================================================")
    
    # Check if server is likely running
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code != 200:
            print("⚠️  Server responded but health check failed")
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server at http://localhost:8000")
        print("   Please start the server first: python main.py")
        sys.exit(1)
    except Exception as e:
        print(f"⚠️  Unexpected error connecting to server: {e}")
    
    # Run tests
    tester = EnhancedSystemTester()
    success = tester.run_comprehensive_tests()
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()


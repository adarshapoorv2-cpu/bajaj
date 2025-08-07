#!/usr/bin/env python3
"""
Test script for the LLM-Powered Intelligent Query-Retrieval System API
"""

import requests
import json
import tempfile
import os
import time
from typing import Dict, Any, List

class APITester:
    """Test class for API endpoints"""
    
    def __init__(self, base_url: str = "http://localhost:8000", token: str = "hackrx-demo-token"):
        self.base_url = base_url
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
        self.upload_headers = {
            "Authorization": f"Bearer {token}"
        }
    
    def test_health_check(self) -> bool:
        """Test the health check endpoint"""
        print("Testing health check endpoint...")
        try:
            response = requests.get(f"{self.base_url}/health")
            if response.status_code == 200:
                print("✓ Health check passed")
                return True
            else:
                print(f"✗ Health check failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"✗ Health check error: {str(e)}")
            return False
    
    def test_authentication(self) -> bool:
        """Test authentication with invalid token"""
        print("Testing authentication...")
        try:
            # Test with invalid token
            invalid_headers = {"Authorization": "Bearer invalid-token"}
            response = requests.get(f"{self.base_url}/api/v1/stats", headers=invalid_headers)
            
            if response.status_code == 401:
                print("✓ Authentication test passed (correctly rejected invalid token)")
                return True
            else:
                print(f"✗ Authentication test failed: expected 401, got {response.status_code}")
                return False
        except Exception as e:
            print(f"✗ Authentication test error: {str(e)}")
            return False
    
    def test_system_stats(self) -> bool:
        """Test system statistics endpoint"""
        print("Testing system statistics...")
        try:
            response = requests.get(f"{self.base_url}/api/v1/stats", headers=self.headers)
            if response.status_code == 200:
                data = response.json()
                print("✓ System stats retrieved successfully")
                print(f"  Vector store stats: {data.get('vector_store_stats', {})}")
                return True
            else:
                print(f"✗ System stats failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"✗ System stats error: {str(e)}")
            return False
    
    def create_test_document(self, content: str, suffix: str = ".txt") -> str:
        """Create a temporary test document"""
        with tempfile.NamedTemporaryFile(mode='w', suffix=suffix, delete=False) as f:
            f.write(content)
            return f.name
    
    def test_document_upload(self) -> bool:
        """Test document upload endpoint"""
        print("Testing document upload...")
        try:
            # Create test document
            test_content = """
            INSURANCE POLICY DOCUMENT
            
            Policy Number: INS-2024-001
            Coverage: Medical Expenses
            Coverage Limit: $15,000 per year
            Deductible: $750
            
            Terms and Conditions:
            1. Claims must be filed within 45 days of the incident
            2. Pre-authorization required for procedures over $1,000
            3. Emergency care is covered without pre-authorization
            4. Annual wellness checkups are fully covered
            
            Exclusions:
            - Cosmetic procedures
            - Experimental treatments
            - Pre-existing conditions (first 12 months)
            """
            
            test_file = self.create_test_document(test_content)
            
            # Upload the document
            with open(test_file, 'rb') as f:
                files = {'files': ('test_policy.txt', f, 'text/plain')}
                response = requests.post(
                    f"{self.base_url}/api/v1/upload",
                    headers=self.upload_headers,
                    files=files
                )
            
            # Clean up
            os.unlink(test_file)
            
            if response.status_code == 200:
                data = response.json()
                print("✓ Document upload successful")
                print(f"  Processed chunks: {data.get('processed_chunks', 0)}")
                return True
            else:
                print(f"✗ Document upload failed: {response.status_code}")
                print(f"  Response: {response.text}")
                return False
                
        except Exception as e:
            print(f"✗ Document upload error: {str(e)}")
            return False
    
    def test_query_processing(self) -> bool:
        """Test the main query processing endpoint"""
        print("Testing query processing...")
        try:
            # First, ensure we have a document uploaded
            test_content = """
            EMPLOYEE HANDBOOK
            
            Remote Work Policy:
            Employees may work remotely up to 3 days per week with manager approval.
            Remote work equipment will be provided by the company.
            
            Vacation Policy:
            - New employees: 10 days per year
            - 2-5 years: 15 days per year  
            - 5+ years: 20 days per year
            - Vacation must be requested 2 weeks in advance
            
            Benefits:
            - Health insurance (company pays 80%)
            - Dental insurance (company pays 100%)
            - 401k matching up to 4%
            - Life insurance (2x annual salary)
            """
            
            test_file = self.create_test_document(test_content)
            
            # Test query
            query_data = {
                "documents": [test_file],
                "questions": [
                    "How many vacation days do new employees get?",
                    "What is the remote work policy?",
                    "What percentage does the company pay for health insurance?"
                ]
            }
            
            response = requests.post(
                f"{self.base_url}/api/v1/hackrx/run",
                headers=self.headers,
                json=query_data
            )
            
            # Clean up
            os.unlink(test_file)
            
            if response.status_code == 200:
                data = response.json()
                answers = data.get('answers', [])
                print(f"✓ Query processing successful - {len(answers)} answers generated")
                
                for i, answer in enumerate(answers[:2]):  # Show first 2 answers
                    print(f"  Question {i+1}: {answer.get('question', '')}")
                    print(f"  Answer: {answer.get('answer', '')[:100]}...")
                    print(f"  Confidence: {answer.get('confidence', 0)}")
                
                return True
            else:
                print(f"✗ Query processing failed: {response.status_code}")
                print(f"  Response: {response.text}")
                return False
                
        except Exception as e:
            print(f"✗ Query processing error: {str(e)}")
            return False
    
    def test_query_suggestions(self) -> bool:
        """Test query suggestions endpoint"""
        print("Testing query suggestions...")
        try:
            response = requests.get(
                f"{self.base_url}/api/v1/suggestions?partial_query=insurance",
                headers=self.headers
            )
            
            if response.status_code == 200:
                data = response.json()
                suggestions = data.get('suggestions', [])
                print(f"✓ Query suggestions retrieved - {len(suggestions)} suggestions")
                for suggestion in suggestions[:3]:
                    print(f"  - {suggestion}")
                return True
            else:
                print(f"✗ Query suggestions failed: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"✗ Query suggestions error: {str(e)}")
            return False
    
    def test_clear_system(self) -> bool:
        """Test system clear endpoint"""
        print("Testing system clear...")
        try:
            response = requests.delete(f"{self.base_url}/api/v1/clear", headers=self.headers)
            
            if response.status_code == 200:
                print("✓ System clear successful")
                return True
            else:
                print(f"✗ System clear failed: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"✗ System clear error: {str(e)}")
            return False
    
    def run_all_tests(self) -> Dict[str, bool]:
        """Run all tests and return results"""
        print("="*60)
        print("LLM-Powered Query-Retrieval System API Tests")
        print("="*60)
        
        tests = [
            ("Health Check", self.test_health_check),
            ("Authentication", self.test_authentication),
            ("System Stats", self.test_system_stats),
            ("Document Upload", self.test_document_upload),
            ("Query Processing", self.test_query_processing),
            ("Query Suggestions", self.test_query_suggestions),
            ("System Clear", self.test_clear_system)
        ]
        
        results = {}
        passed = 0
        total = len(tests)
        
        for test_name, test_func in tests:
            print(f"\n--- {test_name} ---")
            try:
                result = test_func()
                results[test_name] = result
                if result:
                    passed += 1
            except Exception as e:
                print(f"✗ {test_name} failed with exception: {str(e)}")
                results[test_name] = False
            
            time.sleep(1)  # Brief pause between tests
        
        print("\n" + "="*60)
        print("TEST SUMMARY")
        print("="*60)
        print(f"Passed: {passed}/{total}")
        print(f"Failed: {total - passed}/{total}")
        
        for test_name, result in results.items():
            status = "✓ PASS" if result else "✗ FAIL"
            print(f"{status}: {test_name}")
        
        return results

def main():
    """Main function to run tests"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Test the HackRx Query System API")
    parser.add_argument("--url", default="http://localhost:8000", help="Base URL of the API")
    parser.add_argument("--token", default="hackrx-demo-token", help="API token")
    parser.add_argument("--test", help="Run specific test (health, auth, stats, upload, query, suggestions, clear)")
    
    args = parser.parse_args()
    
    tester = APITester(base_url=args.url, token=args.token)
    
    if args.test:
        # Run specific test
        test_methods = {
            "health": tester.test_health_check,
            "auth": tester.test_authentication,
            "stats": tester.test_system_stats,
            "upload": tester.test_document_upload,
            "query": tester.test_query_processing,
            "suggestions": tester.test_query_suggestions,
            "clear": tester.test_clear_system
        }
        
        if args.test in test_methods:
            print(f"Running {args.test} test...")
            result = test_methods[args.test]()
            print(f"Test result: {'PASS' if result else 'FAIL'}")
        else:
            print(f"Unknown test: {args.test}")
            print(f"Available tests: {', '.join(test_methods.keys())}")
    else:
        # Run all tests
        tester.run_all_tests()

if __name__ == "__main__":
    main()


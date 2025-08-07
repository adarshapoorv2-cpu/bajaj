#!/usr/bin/env python3
"""
Comprehensive test script for the LLM Document Processing System
"""

import requests
import json
import time
import os
import sys

# Configuration
BASE_URL = "http://localhost:8000"
API_TOKEN = "hackrx-demo-token"
HEADERS = {
    "Authorization": f"Bearer {API_TOKEN}",
    "Content-Type": "application/json"
}

def test_health_check():
    """Test the health check endpoint"""
    print("Testing health check...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print("✅ Health check passed")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check error: {str(e)}")
        return False

def test_document_upload():
    """Test document upload functionality"""
    print("Testing document upload...")
    
    # Check if the PDF file exists
    pdf_path = "BAJHLIP23020V012223.pdf"
    if not os.path.exists(pdf_path):
        print(f"❌ PDF file not found: {pdf_path}")
        return False
    
    try:
        with open(pdf_path, 'rb') as f:
            files = {'files': f}
            headers = {"Authorization": f"Bearer {API_TOKEN}"}
            response = requests.post(f"{BASE_URL}/api/v1/upload", headers=headers, files=files)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Document upload successful: {data['processed_chunks']} chunks processed")
            return True
        else:
            print(f"❌ Document upload failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Document upload error: {str(e)}")
        return False

def test_query_processing():
    """Test query processing with various questions"""
    print("Testing query processing...")
    
    test_queries = [
        "Is knee surgery covered under this insurance policy?",
        "What is the waiting period for pre-existing diseases?",
        "What are the exclusions in this policy?",
        "46-year-old male, knee surgery in Pune, 3-month-old insurance policy",
        "What is the sum insured amount?",
        "Are dental treatments covered?"
    ]
    
    success_count = 0
    
    for query in test_queries:
        try:
            payload = {
                "documents": [],
                "questions": [query]
            }
            
            response = requests.post(f"{BASE_URL}/api/v1/hackrx/run", headers=HEADERS, json=payload)
            
            if response.status_code == 200:
                data = response.json()
                answer = data['answers'][0]
                print(f"✅ Query: '{query[:50]}...'")
                print(f"   Answer: {answer['answer'][:100]}...")
                print(f"   Confidence: {answer['confidence']}")
                print(f"   Sources: {len(answer['sources'])}")
                success_count += 1
            else:
                print(f"❌ Query failed: {query[:50]}... - {response.status_code}")
        
        except Exception as e:
            print(f"❌ Query error: {query[:50]}... - {str(e)}")
        
        time.sleep(1)  # Small delay between requests
    
    print(f"Query processing: {success_count}/{len(test_queries)} successful")
    return success_count == len(test_queries)

def test_system_stats():
    """Test system statistics endpoint"""
    print("Testing system statistics...")
    
    try:
        response = requests.get(f"{BASE_URL}/api/v1/stats", headers=HEADERS)
        
        if response.status_code == 200:
            data = response.json()
            print("✅ System stats retrieved:")
            print(f"   Total chunks: {data['vector_store_stats']['total_chunks']}")
            print(f"   Embedding dimension: {data['vector_store_stats']['embedding_dimension']}")
            print(f"   Model: {data['system_info']['model_name']}")
            print(f"   Cached queries: {data['cache_stats']['cached_queries']}")
            return True
        else:
            print(f"❌ System stats failed: {response.status_code}")
            return False
    
    except Exception as e:
        print(f"❌ System stats error: {str(e)}")
        return False

def test_error_handling():
    """Test error handling scenarios"""
    print("Testing error handling...")
    
    # Test unauthorized access
    try:
        response = requests.get(f"{BASE_URL}/api/v1/stats")
        if response.status_code == 401:
            print("✅ Unauthorized access properly rejected")
        else:
            print(f"❌ Unauthorized access not handled: {response.status_code}")
    except Exception as e:
        print(f"❌ Error handling test failed: {str(e)}")
    
    # Test invalid query
    try:
        payload = {"documents": [], "questions": []}
        response = requests.post(f"{BASE_URL}/api/v1/hackrx/run", headers=HEADERS, json=payload)
        if response.status_code == 400:
            print("✅ Empty questions properly rejected")
        else:
            print(f"❌ Empty questions not handled: {response.status_code}")
    except Exception as e:
        print(f"❌ Error handling test failed: {str(e)}")

def run_comprehensive_test():
    """Run all tests"""
    print("=" * 60)
    print("LLM Document Processing System - Comprehensive Test")
    print("=" * 60)
    
    tests = [
        ("Health Check", test_health_check),
        ("Document Upload", test_document_upload),
        ("Query Processing", test_query_processing),
        ("System Statistics", test_system_stats),
        ("Error Handling", test_error_handling)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n--- {test_name} ---")
        try:
            if test_func():
                passed += 1
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {str(e)}")
    
    print("\n" + "=" * 60)
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! System is working correctly.")
        return True
    else:
        print("⚠️  Some tests failed. Please check the system configuration.")
        return False

if __name__ == "__main__":
    # Check if server is running
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code != 200:
            print("❌ Server is not responding. Please start the server first:")
            print("   python main.py")
            sys.exit(1)
    except requests.exceptions.RequestException:
        print("❌ Cannot connect to server. Please start the server first:")
        print("   python main.py")
        sys.exit(1)
    
    # Run tests
    success = run_comprehensive_test()
    sys.exit(0 if success else 1)


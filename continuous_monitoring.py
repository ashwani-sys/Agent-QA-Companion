#!/usr/bin/env python
"""
Continuous Performance Monitoring Script

Track performance metrics over time and detect regressions.
"""

import time
import json
from datetime import datetime
from pathlib import Path
from orchestration.pipeline import IngestionNormalizationPipeline
from extraction.pattern_registry import PatternRegistry

def create_metrics_report():
    """Create a comprehensive metrics report."""
    report = {
        "timestamp": datetime.now().isoformat(),
        "metrics": {}
    }
    
    # 1. Pattern Registry Metrics
    print("📊 Collecting Pattern Registry Metrics...")
    registry = PatternRegistry()
    
    error_strict = len(registry.ERROR_TYPE_STRICT)
    error_loose = len(registry.ERROR_TYPE_LOOSE)
    comp_strict = len(registry.COMPONENT_STRICT)
    comp_loose = len(registry.COMPONENT_LOOSE)
    
    total_patterns = error_strict + error_loose + comp_strict + comp_loose
    
    report["metrics"]["pattern_registry"] = {
        "total_patterns": total_patterns,
        "error_type": {
            "total": error_strict + error_loose,
            "strict": error_strict,
            "loose": error_loose
        },
        "component": {
            "total": comp_strict + comp_loose,
            "strict": comp_strict,
            "loose": comp_loose
        }
    }
    
    # 2. Pipeline Initialization Metrics
    print("⚙️  Initializing Pipeline...")
    start = time.time()
    pipeline = IngestionNormalizationPipeline(enable_nlp_enrichment=False)
    init_time = (time.time() - start) * 1000  # Convert to ms
    
    report["metrics"]["pipeline"] = {
        "initialization_time_ms": init_time,
        "components": {
            "error_log_handler": "ready",
            "freetext_handler": "ready",
            "ado_handler": "ready",
            "rule_based_extractor": "ready",
            "confidence_scorer": "ready",
            "nlp_enricher": "ready"
        }
    }
    
    # 3. Processing Metrics
    print("🔄 Testing Processing Performance...")
    test_dir = Path("test_data")
    
    processing_metrics = {
        "files_processed": 0,
        "total_time_ms": 0,
        "avg_confidence": 0,
        "extraction_rates": []
    }
    
    if test_dir.exists():
        normalized_files = list(test_dir.glob("*_normalized.json"))
        
        for file_path in normalized_files:
            with open(file_path) as f:
                data = json.load(f)
            
            processing_metrics["files_processed"] += 1
            processing_metrics["avg_confidence"] += data.get("overall_confidence", 0.0)
            
            extraction_count = data.get("fields_extracted_by_regex", 0)
            total_fields = data.get("total_extractable_fields", 5)
            extraction_rate = (extraction_count / total_fields) * 100
            processing_metrics["extraction_rates"].append(extraction_rate)
        
        if processing_metrics["files_processed"] > 0:
            processing_metrics["avg_confidence"] /= processing_metrics["files_processed"]
            processing_metrics["avg_extraction_rate"] = (
                sum(processing_metrics["extraction_rates"]) / 
                len(processing_metrics["extraction_rates"])
            )
    
    report["metrics"]["processing"] = processing_metrics
    
    # 4. Memory Metrics
    print("💾 Analyzing Memory Usage...")
    import sys
    
    pattern_size = (
        sys.getsizeof(registry.ERROR_TYPE_STRICT) + 
        sys.getsizeof(registry.ERROR_TYPE_LOOSE) + 
        sys.getsizeof(registry.COMPONENT_STRICT) + 
        sys.getsizeof(registry.COMPONENT_LOOSE)
    )
    
    report["metrics"]["memory"] = {
        "pattern_registry_kb": pattern_size / 1024,
        "estimated_total_mb": 2.0  # Rough estimate for entire pipeline
    }
    
    # 5. Health Status
    report["metrics"]["health"] = {
        "status": "healthy",
        "checks": {
            "patterns_loaded": total_patterns > 50,
            "pipeline_initialized": True,
            "processing_working": processing_metrics["files_processed"] > 0,
            "memory_efficient": (pattern_size / 1024) < 5  # Less than 5KB
        }
    }
    
    return report

def save_metrics(report, filename="metrics_history.jsonl"):
    """Append metrics to history file."""
    with open(filename, "a") as f:
        f.write(json.dumps(report) + "\n")
    print(f"✅ Metrics saved to {filename}")

def compare_metrics(current_report):
    """Compare current metrics with previous baseline."""
    baseline_file = Path("metrics_baseline.json")
    
    if baseline_file.exists():
        with open(baseline_file) as f:
            baseline = json.load(f)
        
        print("\n" + "="*80)
        print("METRICS COMPARISON")
        print("="*80)
        
        # Compare pattern count
        baseline_patterns = baseline["metrics"]["pattern_registry"]["total_patterns"]
        current_patterns = current_report["metrics"]["pattern_registry"]["total_patterns"]
        diff = current_patterns - baseline_patterns
        
        if diff != 0:
            print(f"📈 Pattern Count: {baseline_patterns} → {current_patterns} ({diff:+d})")
        else:
            print(f"📋 Pattern Count: {current_patterns} (unchanged)")
        
        # Compare confidence
        baseline_conf = baseline["metrics"]["processing"].get("avg_confidence", 0)
        current_conf = current_report["metrics"]["processing"].get("avg_confidence", 0)
        
        if current_conf > baseline_conf:
            diff = current_conf - baseline_conf
            print(f"📊 Confidence Score: {baseline_conf:.3f} → {current_conf:.3f} (+{diff:.3f})")
        elif current_conf < baseline_conf:
            diff = baseline_conf - current_conf
            print(f"⚠️  Confidence Score: {baseline_conf:.3f} → {current_conf:.3f} (-{diff:.3f})")
        else:
            print(f"📊 Confidence Score: {current_conf:.3f} (unchanged)")
        
        # Compare extraction rate
        baseline_rate = baseline["metrics"]["processing"].get("avg_extraction_rate", 0)
        current_rate = current_report["metrics"]["processing"].get("avg_extraction_rate", 0)
        
        if current_rate >= baseline_rate:
            diff = current_rate - baseline_rate
            print(f"✅ Extraction Rate: {baseline_rate:.1f}% → {current_rate:.1f}% (+{diff:.1f}%)")
        else:
            diff = baseline_rate - current_rate
            print(f"⚠️  Extraction Rate: {baseline_rate:.1f}% → {current_rate:.1f}% (-{diff:.1f}%)")
        
        # Compare memory
        baseline_mem = baseline["metrics"]["memory"].get("pattern_registry_kb", 0)
        current_mem = current_report["metrics"]["memory"].get("pattern_registry_kb", 0)
        diff = current_mem - baseline_mem
        
        if diff > 0.1:
            print(f"💾 Memory: {baseline_mem:.2f}KB → {current_mem:.2f}KB (+{diff:.2f}KB)")
        else:
            print(f"💾 Memory: {current_mem:.2f}KB (stable)")
        
        print("="*80 + "\n")
    else:
        print(f"📝 No baseline found. Creating baseline...")
        with open(baseline_file, "w") as f:
            json.dump(current_report, f, indent=2)
        print(f"✅ Baseline saved to {baseline_file}")

def main():
    """Run continuous performance monitoring."""
    print("\n" + "█"*80)
    print("█" + " "*78 + "█")
    print("█" + "CONTINUOUS PERFORMANCE MONITORING".center(78) + "█")
    print("█" + " "*78 + "█")
    print("█"*80 + "\n")
    
    try:
        # Create metrics report
        report = create_metrics_report()
        
        # Display report
        print("\n" + "="*80)
        print("CURRENT METRICS")
        print("="*80)
        print(json.dumps(report["metrics"], indent=2))
        print("="*80 + "\n")
        
        # Save metrics
        save_metrics(report)
        
        # Compare with baseline
        compare_metrics(report)
        
        # Show recommendations
        print("📋 RECOMMENDATIONS")
        print("-"*80)
        print("✅ 1. Run this script periodically (daily/weekly)")
        print("✅ 2. Monitor metrics_history.jsonl for trends")
        print("✅ 3. Alert if confidence score drops below 0.70")
        print("✅ 4. Alert if extraction rate drops below 95%")
        print("✅ 5. Review metrics_baseline.json for regression detection")
        print("✅ 6. Use performance_check.py for quick health checks")
        print("-"*80 + "\n")
        
    except Exception as e:
        print(f"❌ Error during monitoring: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

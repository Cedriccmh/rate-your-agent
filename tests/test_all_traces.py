"""
Comprehensive Test Script for Decision Extractor
Tests on all real trace files from examples folder and provides accuracy metrics
"""
import json
import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from collections import defaultdict, Counter
from decision_extractor import HybridDecisionExtractor
import io

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


class DecisionExtractorTester:
    """Comprehensive tester for decision extractor"""
    
    def __init__(self, examples_dir='examples'):
        self.examples_dir = examples_dir
        self.extractor = HybridDecisionExtractor()
        self.results = {
            'files_processed': 0,
            'total_thinking_blocks': 0,
            'decisions_extracted': 0,
            'extraction_rate': 0.0,
            'confidence_distribution': defaultdict(int),
            'pattern_frequency': Counter(),
            'source_distribution': Counter(),
            'file_results': [],
            'low_confidence_samples': [],
            'high_confidence_samples': [],
            'missed_decisions_samples': [],
            'false_positive_candidates': []
        }
    
    def test_all_traces(self):
        """Test all trace files in examples directory"""
        
        trace_files = [f for f in os.listdir(self.examples_dir) if f.endswith('.json')]
        
        print("=" * 100)
        print(f"{'DECISION EXTRACTOR COMPREHENSIVE TEST':^100}")
        print("=" * 100)
        print(f"\nFound {len(trace_files)} trace files in '{self.examples_dir}' directory")
        print(f"Testing with improved patterns...\n")
        
        for i, filename in enumerate(trace_files, 1):
            filepath = os.path.join(self.examples_dir, filename)
            
            try:
                result = self._test_single_file(filepath, filename)
                self.results['file_results'].append(result)
                
                # Progress indicator
                if i % 10 == 0:
                    print(f"  [{i}/{len(trace_files)}] Processed...")
                    
            except Exception as e:
                print(f"  ERROR processing {filename}: {e}")
                continue
        
        print(f"\n  [✓] Completed processing {len(trace_files)} files\n")
        
        # Calculate final statistics
        self._calculate_statistics()
        
        # Display results
        self._display_results()
        
        # Save detailed report
        self._save_report()
    
    def _test_single_file(self, filepath, filename):
        """Test a single trace file"""
        
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        file_result = {
            'filename': filename,
            'thinking_blocks': 0,
            'decisions_extracted': 0,
            'extraction_rate': 0.0,
            'avg_confidence': 0.0,
            'decisions': []
        }
        
        confidences = []
        
        for item in data.get('conversation', []):
            if item.get('type') != 'ASSISTANT':
                continue
            
            thinking = item.get('thinking')
            if not thinking or len(thinking.strip()) < 10:
                continue
            
            file_result['thinking_blocks'] += 1
            self.results['total_thinking_blocks'] += 1
            
            # Extract decision
            extraction = self.extractor.extract(thinking.strip(), use_llm_validation=False)
            
            if extraction:
                file_result['decisions_extracted'] += 1
                self.results['decisions_extracted'] += 1
                confidences.append(extraction.confidence)
                
                # Track confidence distribution
                conf_bucket = self._get_confidence_bucket(extraction.confidence)
                self.results['confidence_distribution'][conf_bucket] += 1
                
                # Track pattern frequency
                for pattern in extraction.matched_patterns:
                    self.results['pattern_frequency'][pattern] += 1
                
                # Track source distribution
                self.results['source_distribution'][extraction.extraction_source] += 1
                
                # Collect samples
                decision_data = {
                    'file': filename,
                    'thinking': thinking[:200] + '...' if len(thinking) > 200 else thinking,
                    'decision': extraction.decision_text,
                    'confidence': extraction.confidence,
                    'patterns': extraction.matched_patterns,
                    'source': extraction.extraction_source
                }
                
                file_result['decisions'].append(decision_data)
                
                # Collect interesting samples
                if extraction.confidence < 0.5:
                    self.results['low_confidence_samples'].append(decision_data)
                elif extraction.confidence >= 0.9:
                    self.results['high_confidence_samples'].append(decision_data)
            else:
                # Check if this might be a missed decision
                if self._might_be_decision(thinking):
                    self.results['missed_decisions_samples'].append({
                        'file': filename,
                        'thinking': thinking[:200] + '...' if len(thinking) > 200 else thinking
                    })
        
        # Calculate file-level stats
        if file_result['thinking_blocks'] > 0:
            file_result['extraction_rate'] = (
                file_result['decisions_extracted'] / file_result['thinking_blocks'] * 100
            )
        
        if confidences:
            file_result['avg_confidence'] = sum(confidences) / len(confidences)
        
        return file_result
    
    def _get_confidence_bucket(self, confidence):
        """Get confidence bucket for distribution"""
        if confidence < 0.3:
            return '0.0-0.3 (Very Low)'
        elif confidence < 0.5:
            return '0.3-0.5 (Low)'
        elif confidence < 0.7:
            return '0.5-0.7 (Medium)'
        elif confidence < 0.9:
            return '0.7-0.9 (High)'
        else:
            return '0.9-1.0 (Very High)'
    
    def _might_be_decision(self, thinking):
        """Heuristic to check if thinking might contain a missed decision"""
        decision_indicators = [
            '需要', '应该', '让我', '查找', '搜索', '分析', '检查',
            'need', 'should', 'let me', 'search', 'find', 'analyze', 'check'
        ]
        
        thinking_lower = thinking.lower()
        return any(indicator in thinking_lower for indicator in decision_indicators)
    
    def _calculate_statistics(self):
        """Calculate final statistics"""
        if self.results['total_thinking_blocks'] > 0:
            self.results['extraction_rate'] = (
                self.results['decisions_extracted'] / self.results['total_thinking_blocks'] * 100
            )
        
        self.results['files_processed'] = len(self.results['file_results'])
    
    def _display_results(self):
        """Display comprehensive test results"""
        
        print("=" * 100)
        print(f"{'OVERALL STATISTICS':^100}")
        print("=" * 100)
        
        print(f"\n📁 Files Processed: {self.results['files_processed']}")
        print(f"💭 Total Thinking Blocks: {self.results['total_thinking_blocks']}")
        print(f"✅ Decisions Extracted: {self.results['decisions_extracted']}")
        print(f"📊 Extraction Rate: {self.results['extraction_rate']:.1f}%")
        
        # Confidence distribution
        print(f"\n{'=' * 100}")
        print(f"{'CONFIDENCE DISTRIBUTION':^100}")
        print(f"{'=' * 100}\n")
        
        total_extracted = self.results['decisions_extracted']
        for bucket in ['0.0-0.3 (Very Low)', '0.3-0.5 (Low)', '0.5-0.7 (Medium)', 
                       '0.7-0.9 (High)', '0.9-1.0 (Very High)']:
            count = self.results['confidence_distribution'][bucket]
            percentage = (count / total_extracted * 100) if total_extracted > 0 else 0
            bar = '█' * int(percentage / 2)
            print(f"  {bucket:25} {count:4d} ({percentage:5.1f}%) {bar}")
        
        # Pattern frequency
        print(f"\n{'=' * 100}")
        print(f"{'PATTERN FREQUENCY (Top 10)':^100}")
        print(f"{'=' * 100}\n")
        
        for pattern, count in self.results['pattern_frequency'].most_common(10):
            percentage = (count / total_extracted * 100) if total_extracted > 0 else 0
            print(f"  {pattern:30} {count:4d} ({percentage:5.1f}%)")
        
        # Source distribution
        print(f"\n{'=' * 100}")
        print(f"{'EXTRACTION SOURCE DISTRIBUTION':^100}")
        print(f"{'=' * 100}\n")
        
        for source, count in self.results['source_distribution'].most_common():
            percentage = (count / total_extracted * 100) if total_extracted > 0 else 0
            print(f"  {source:40} {count:4d} ({percentage:5.1f}%)")
        
        # Accuracy analysis
        self._display_accuracy_analysis()
        
        # Limitations
        self._display_limitations()
        
        # Samples
        self._display_samples()
    
    def _display_accuracy_analysis(self):
        """Display accuracy analysis"""
        
        print(f"\n{'=' * 100}")
        print(f"{'ACCURACY ANALYSIS':^100}")
        print(f"{'=' * 100}\n")
        
        high_conf = self.results['confidence_distribution']['0.9-1.0 (Very High)']
        medium_high_conf = self.results['confidence_distribution']['0.7-0.9 (High)']
        low_conf = self.results['confidence_distribution']['0.3-0.5 (Low)']
        very_low_conf = self.results['confidence_distribution']['0.0-0.3 (Very Low)']
        
        total = self.results['decisions_extracted']
        
        print(f"✅ High Quality Extractions (conf >= 0.7):")
        high_quality = high_conf + medium_high_conf
        high_quality_pct = (high_quality / total * 100) if total > 0 else 0
        print(f"   {high_quality}/{total} ({high_quality_pct:.1f}%)")
        
        print(f"\n⚠️  Low Quality Extractions (conf < 0.5):")
        low_quality = low_conf + very_low_conf
        low_quality_pct = (low_quality / total * 100) if total > 0 else 0
        print(f"   {low_quality}/{total} ({low_quality_pct:.1f}%)")
        
        print(f"\n📈 Potential False Positives (very low confidence):")
        false_pos_pct = (very_low_conf / total * 100) if total > 0 else 0
        print(f"   {very_low_conf}/{total} ({false_pos_pct:.1f}%)")
        
        print(f"\n📉 Potential False Negatives (missed decisions with indicators):")
        missed = len(self.results['missed_decisions_samples'])
        total_blocks = self.results['total_thinking_blocks']
        missed_pct = (missed / total_blocks * 100) if total_blocks > 0 else 0
        print(f"   {missed}/{total_blocks} ({missed_pct:.1f}%)")
    
    def _display_limitations(self):
        """Display identified limitations"""
        
        print(f"\n{'=' * 100}")
        print(f"{'IDENTIFIED LIMITATIONS':^100}")
        print(f"{'=' * 100}\n")
        
        limitations = []
        
        # Check for low confidence rate
        low_conf_rate = (
            self.results['confidence_distribution']['0.3-0.5 (Low)'] + 
            self.results['confidence_distribution']['0.0-0.3 (Very Low)']
        ) / max(self.results['decisions_extracted'], 1) * 100
        
        if low_conf_rate > 20:
            limitations.append(
                f"❌ High rate of low-confidence extractions ({low_conf_rate:.1f}%)"
            )
        
        # Check extraction rate
        if self.results['extraction_rate'] < 70:
            limitations.append(
                f"❌ Low extraction rate ({self.results['extraction_rate']:.1f}%) - may be missing many decisions"
            )
        elif self.results['extraction_rate'] > 95:
            limitations.append(
                f"⚠️  Very high extraction rate ({self.results['extraction_rate']:.1f}%) - may be over-extracting"
            )
        
        # Check pattern coverage
        intent_count = self.results['pattern_frequency']['intent_verb']
        action_count = self.results['pattern_frequency']['action_verb']
        
        if intent_count < self.results['decisions_extracted'] * 0.5:
            limitations.append(
                f"⚠️  Low intent verb detection ({intent_count}/{self.results['decisions_extracted']}) - may need more patterns"
            )
        
        if action_count < self.results['decisions_extracted'] * 0.5:
            limitations.append(
                f"⚠️  Low action verb detection ({action_count}/{self.results['decisions_extracted']}) - may need more patterns"
            )
        
        # Check source diversity
        last_sent_pct = (
            self.results['source_distribution']['last_sentence'] / 
            max(self.results['decisions_extracted'], 1) * 100
        )
        
        if last_sent_pct > 40:
            limitations.append(
                f"⚠️  Heavy reliance on last_sentence extraction ({last_sent_pct:.1f}%) - pattern matching may be weak"
            )
        
        if not limitations:
            print("✅ No major limitations identified!")
            print("   Extractor performing within expected parameters.")
        else:
            for i, limitation in enumerate(limitations, 1):
                print(f"{i}. {limitation}")
        
        # Recommendations
        print(f"\n{'RECOMMENDATIONS':^100}")
        print("-" * 100 + "\n")
        
        if low_conf_rate > 20:
            print("➤ Add more specific patterns for common decision types")
            print("➤ Consider enabling LLM validation for conf < 0.5 cases")
        
        if self.results['extraction_rate'] < 70:
            print("➤ Review missed decision samples to identify missing patterns")
            print("➤ Consider lowering confidence threshold or adding pattern variants")
        
        if last_sent_pct > 40:
            print("➤ Strengthen intent+action pattern matching")
            print("➤ Add more domain-specific patterns")
    
    def _display_samples(self):
        """Display sample extractions"""
        
        print(f"\n{'=' * 100}")
        print(f"{'SAMPLE EXTRACTIONS':^100}")
        print(f"{'=' * 100}\n")
        
        # High confidence samples
        print("✅ HIGH CONFIDENCE SAMPLES (Top 5):\n")
        for i, sample in enumerate(self.results['high_confidence_samples'][:5], 1):
            print(f"{i}. [{sample['file'][:50]}]")
            print(f"   Confidence: {sample['confidence']:.2f}")
            print(f"   Decision: {sample['decision'][:80]}...")
            print(f"   Patterns: {', '.join(sample['patterns'])}")
            print()
        
        # Low confidence samples
        if self.results['low_confidence_samples']:
            print("\n⚠️  LOW CONFIDENCE SAMPLES (Top 5):\n")
            for i, sample in enumerate(self.results['low_confidence_samples'][:5], 1):
                print(f"{i}. [{sample['file'][:50]}]")
                print(f"   Confidence: {sample['confidence']:.2f}")
                print(f"   Decision: {sample['decision'][:80]}...")
                print(f"   Patterns: {', '.join(sample['patterns'])}")
                print()
        
        # Missed decisions
        if self.results['missed_decisions_samples']:
            print("\n❌ POTENTIAL MISSED DECISIONS (Top 5):\n")
            for i, sample in enumerate(self.results['missed_decisions_samples'][:5], 1):
                print(f"{i}. [{sample['file'][:50]}]")
                print(f"   Thinking: {sample['thinking']}")
                print()
    
    def _save_report(self):
        """Save detailed report to JSON"""
        
        report = {
            'summary': {
                'files_processed': self.results['files_processed'],
                'total_thinking_blocks': self.results['total_thinking_blocks'],
                'decisions_extracted': self.results['decisions_extracted'],
                'extraction_rate': self.results['extraction_rate']
            },
            'confidence_distribution': dict(self.results['confidence_distribution']),
            'pattern_frequency': dict(self.results['pattern_frequency'].most_common(20)),
            'source_distribution': dict(self.results['source_distribution']),
            'high_confidence_samples': self.results['high_confidence_samples'][:10],
            'low_confidence_samples': self.results['low_confidence_samples'][:10],
            'missed_decisions_samples': self.results['missed_decisions_samples'][:10]
        }
        
        output_file = 'test_all_traces_report.json'
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        print(f"\n{'=' * 100}")
        print(f"Detailed report saved to: {output_file}")
        print("=" * 100)


if __name__ == '__main__':
    tester = DecisionExtractorTester('examples')
    tester.test_all_traces()


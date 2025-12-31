import sys
import os
 
# Add parent directory to path so imports work when running from examples folder
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from examples.demo import main
from examples.batch_demo import batch_process_example

if __name__ == "__main__":
    main()
    batch_process_example()

    print("\n" + "=" * 80)
    print("For docs, see README")
    print("For tests, run: pytest")
    print("Done")
    print("=" * 80)

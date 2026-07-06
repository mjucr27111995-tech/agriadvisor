"""Entry point for running evaluation as a module: python -m evaluation.eval_runner"""

import asyncio

from evaluation.eval_runner import main

if __name__ == "__main__":
    asyncio.run(main())

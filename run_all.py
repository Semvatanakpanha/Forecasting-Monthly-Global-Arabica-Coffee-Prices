"""Execute each numbered notebook in a new kernel in filename order."""
from pathlib import Path
import sys
import nbformat
from nbclient import NotebookClient

folder = Path(__file__).resolve().parent / 'notebooks'
for path in sorted(folder.glob('[0-9][0-9]_*.ipynb')):
    print('Running', path.name, flush=True)
    nb = nbformat.read(path, as_version=4)
    client = NotebookClient(nb, kernel_name='python3', timeout=300,
                            resources={'metadata': {'path': str(folder)}})
    # Always use the environment from which this script was launched.
    client.create_kernel_manager()
    client.km.kernel_spec.argv[0] = sys.executable
    client.execute()
    nbformat.validate(nb)
    nbformat.write(nb, path)
print('Finished. See results/ and results/figures/.')

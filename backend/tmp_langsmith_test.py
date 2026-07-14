import os
os.environ['LANGSMITH_API_KEY'] = 'YOUR_API_KEY_HERE'
os.environ['LANGSMITH_PROJECT'] = 'mountain-safety-agent'
os.environ['LANGSMITH_TRACING'] = 'true'
from langsmith import trace

with trace(name='direct-test', run_type='chain', project_name='mountain-safety-agent') as run:
    print('run_id', getattr(run, 'id', None))

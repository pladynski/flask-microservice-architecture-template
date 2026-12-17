import os

if __name__=="__main__":
    # run application: gg serves Service2 on ws://0.0.0.0:8002/ws
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    os.execvp('gg', ['gg', '--modules', './app/views.py', '--runtime', 'python',
                     '--port', '8002', '--httpPort', os.environ.get('HTTP_PORT', '8012')])

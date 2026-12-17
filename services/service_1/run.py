import os

if __name__=="__main__":
    # run application: gg serves Service1 on ws://0.0.0.0:8001/ws
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    os.execvp('gg', ['gg', '--modules', './app/views.py', '--runtime', 'python',
                     '--port', '8001', '--httpPort', os.environ.get('HTTP_PORT', '8011')])

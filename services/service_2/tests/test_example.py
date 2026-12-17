from app.views import Service2

def test_get_example():
    response = Service2.api_1()
    assert response.msg == "Return data to requester"
    
def test_post_example():
    data = {"key": "value"}
    response = Service2.api_2(data['key'])
    assert response.msg == "Post data with input: value"

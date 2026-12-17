from app.views import Service1

def test_get_example():
    response = Service1.api_1()
    assert response.msg == "Return data to requester"
    
def test_post_example():
    data = {"key": "value"}
    response = Service1.api_2(data['key'])
    assert response.msg == "Post data with input: value"

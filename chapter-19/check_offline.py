"""A guard against accidental Python network requests while loading the local model."""
import socket
from unittest.mock import patch
import private_desk as app

with patch.object(socket.socket, "connect", side_effect=AssertionError("network attempted")) as guard:
    score = app.neural_search()
    for text, code in [("Where can I find my parcel tracking code?", "R1"),
                       ("I have a duplicate invoice charge", "R2"),
                       ("My screen is cracked and needs repair", "R3")]:
        result = app.quote(text, score)
        assert result["source"]["id"] == code and result["review"]
        print(code, "passed")
    guard.assert_not_called()

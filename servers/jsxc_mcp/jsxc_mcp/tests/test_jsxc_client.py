"""Unit tests for jsxc_mcp.client using a mock BOSH XML transport."""

import unittest
import xml.etree.ElementTree as ET

from jsxc_mcp.client import JSXCClient, dispatch_jsxc_tool


class TestJSXCClient(unittest.TestCase):
    def test_test_bosh_server(self):
        captured = []

        def mock_transport(url, headers, body):
            captured.append((url, body))
            root = ET.fromstring(body)
            if root.attrib.get("type") == "terminate":
                return '<body xmlns="http://jabber.org/protocol/httpbind" type="terminate"/>'
            return (
                '<body xmlns="http://jabber.org/protocol/httpbind" sid="sid-123" wait="60" requests="2">'
                '<stream:features xmlns:stream="http://etherx.jabber.org/streams">'
                '<mechanisms xmlns="urn:ietf:params:xml:ns:xmpp-sasl"><mechanism>PLAIN</mechanism></mechanisms>'
                '<register xmlns="http://jabber.org/features/iq-register"/>'
                "</stream:features>"
                "</body>"
            )

        client = JSXCClient(transport=mock_transport)
        res = client.test_bosh_server("https://xmpp.example.com/http-bind", "example.com")
        self.assertTrue(res["reachable"])
        self.assertEqual(res["sid"], "sid-123")
        self.assertEqual(res["sasl_mechanisms"], ["PLAIN"])
        self.assertTrue(res["supports_registration"])
        self.assertEqual(len(captured), 2)

    def test_start_and_pause_prebind_and_disconnect(self):
        sent_bodies = []

        def mock_transport(url, headers, body):
            sent_bodies.append(body)
            root = ET.fromstring(body)
            if "sid" not in root.attrib:
                return '<body xmlns="http://jabber.org/protocol/httpbind" sid="prebind-sid" wait="60"/>'
            if any(el.tag.endswith("auth") for el in root):
                return '<body xmlns="http://jabber.org/protocol/httpbind"><success xmlns="urn:ietf:params:xml:ns:xmpp-sasl"/></body>'
            if root.attrib.get("{urn:xmpp:xbosh}restart") == "true":
                return '<body xmlns="http://jabber.org/protocol/httpbind"/>'
            if any(el.tag.endswith("bind") for el in root.iter()):
                return (
                    '<body xmlns="http://jabber.org/protocol/httpbind">'
                    '<iq type="result" xmlns="jabber:client">'
                    '<bind xmlns="urn:ietf:params:xml:ns:xmpp-bind"><jid>alice@example.com/web</jid></bind>'
                    "</iq></body>"
                )
            return '<body xmlns="http://jabber.org/protocol/httpbind"><iq type="result" xmlns="jabber:client"/></body>'

        client = JSXCClient(transport=mock_transport)
        res = client.start_session("https://xmpp.example.com/http-bind", "alice@example.com", "secret", pause=True)
        self.assertTrue(res["paused"])
        self.assertEqual(res["sid"], "prebind-sid")
        self.assertEqual(res["jid"], "alice@example.com/web")
        self.assertEqual(client.list_sessions()["number_of_cached_accounts"], 1)

        # Pause should not send initial presence (5 requests: open, auth, restart, bind, session)
        self.assertEqual(len(sent_bodies), 5)

        disc = client.disconnect()
        self.assertEqual(disc["disconnected"], ["alice@example.com/web"])
        self.assertEqual(disc["remaining"], 0)

    def test_roster_messaging_and_muc(self):
        def mock_transport(url, headers, body):
            root = ET.fromstring(body)
            xml_str = body
            if "jabber:iq:roster" in xml_str and 'type="get"' in xml_str:
                return (
                    '<body xmlns="http://jabber.org/protocol/httpbind">'
                    '<iq type="result" xmlns="jabber:client">'
                    '<query xmlns="jabber:iq:roster">'
                    '<item jid="bob@example.com" name="Bob" subscription="both"><group>Friends</group></item>'
                    "</query></iq></body>"
                )
            if "muc#owner" in xml_str and 'type="get"' in xml_str:
                return (
                    '<body xmlns="http://jabber.org/protocol/httpbind">'
                    '<iq type="result" xmlns="jabber:client">'
                    '<query xmlns="http://jabber.org/protocol/muc#owner">'
                    '<x xmlns="jabber:x:data" type="form">'
                    '<field var="muc#roomconfig_roomname" type="text-single" label="Room Name"><value>Lounge</value></field>'
                    "</x></query></iq></body>"
                )
            if len(list(root)) == 0:
                return (
                    '<body xmlns="http://jabber.org/protocol/httpbind">'
                    '<message xmlns="jabber:client" from="bob@example.com/phone" to="alice@example.com" type="chat" id="m1">'
                    "<body>Hi Alice!</body>"
                    "</message>"
                    '<presence xmlns="jabber:client" from="bob@example.com/phone"><show>chat</show></presence>'
                    "</body>"
                )
            return '<body xmlns="http://jabber.org/protocol/httpbind"><iq type="result" xmlns="jabber:client"/></body>'

        client = JSXCClient(transport=mock_transport)
        client.attach_session("https://xmpp.example.com/http-bind", "alice@example.com/web", "sid-1", 100)

        roster = client.get_roster()
        self.assertEqual(roster, [{"jid": "bob@example.com", "name": "Bob", "subscription": "both", "groups": ["Friends"]}])

        added = client.add_contact("carol@example.com", name="Carol", groups=["Team"])
        self.assertEqual(added["added"], "carol@example.com")

        sent = client.send_message("bob@example.com", "Hello Bob")
        self.assertTrue(sent["sent"])

        polled = client.poll_stanzas()
        self.assertEqual(polled["messages"][0]["body"], "Hi Alice!")
        self.assertEqual(polled["presences"][0]["show"], "chat")

        joined = client.join_room("room@conference.example.com", "alice")
        self.assertEqual(joined["joined"], "room@conference.example.com/alice")

        cfg = client.get_room_config("room@conference.example.com")
        self.assertEqual(cfg["fields"][0]["values"], ["Lounge"])

        saved = client.submit_room_config("room@conference.example.com", {"muc#roomconfig_persistentroom": True})
        self.assertEqual(saved["configured"], "room@conference.example.com")

        left = client.leave_room("room@conference.example.com", "alice")
        self.assertEqual(left["left"], "room@conference.example.com/alice")

        destroyed = client.destroy_room("room@conference.example.com", reason="Done")
        self.assertEqual(destroyed["destroyed"], "room@conference.example.com")

    def test_build_jsxc_config(self):
        cfg = JSXCClient.build_jsxc_config(
            app_name="Nextcloud",
            roster_visibility="hidden",
            stun_url="stun:stun.example.com:3478",
            turn_url="turns:turn.example.com:5349?transport=tcp",
            turn_username="alice",
            turn_credential="secret-turn",
        )
        self.assertEqual(cfg["options"]["appName"], "Nextcloud")
        self.assertEqual(cfg["options"]["rosterVisibility"], "hidden")
        ice = cfg["options"]["RTCPeerConfig"]["iceServers"]
        self.assertEqual(len(ice), 2)
        self.assertEqual(ice[0]["urls"], "stun:stun.example.com:3478")
        self.assertEqual(ice[1]["username"], "alice")
        self.assertEqual(ice[1]["credential"], "secret-turn")
        self.assertIn("new JSXC(", cfg["snippet"])
        self.assertIn("startCall", cfg["snippet"])

    def test_webrtc_jingle_call_signaling_and_polling(self):
        sent_xml = []

        def mock_transport(url, headers, body):
            sent_xml.append(body)
            root = ET.fromstring(body)
            if len(list(root)) == 0:
                return (
                    '<body xmlns="http://jabber.org/protocol/httpbind">'
                    '<message xmlns="jabber:client" from="bob@example.com/phone" to="alice@example.com/web" type="chat">'
                    '<propose xmlns="urn:xmpp:jingle-message:0" id="call-in-1">'
                    '<description xmlns="urn:xmpp:jingle:apps:rtp:1" media="audio"/>'
                    '<description xmlns="urn:xmpp:jingle:apps:rtp:1" media="video"/>'
                    "</propose>"
                    "</message>"
                    '<iq xmlns="jabber:client" type="set" id="j1" from="bob@example.com/phone" to="alice@example.com/web">'
                    '<jingle xmlns="urn:xmpp:jingle:1" action="session-terminate" sid="call-in-1">'
                    "<reason><success/></reason>"
                    "</jingle>"
                    "</iq>"
                    "</body>"
                )
            return '<body xmlns="http://jabber.org/protocol/httpbind"><iq type="result" xmlns="jabber:client"/></body>'

        client = JSXCClient(transport=mock_transport)
        client.attach_session("https://xmpp.example.com/http-bind", "alice@example.com/web", "sid-call", 500)

        prop = client.propose_call("bob@example.com", audio=True, video=True, call_id="call-out-99")
        self.assertEqual(prop["action"], "propose")
        self.assertEqual(prop["call_id"], "call-out-99")
        self.assertEqual(prop["media"], ["audio", "video"])
        self.assertIn('urn:xmpp:jingle-message:0', sent_xml[-1])
        self.assertIn('media="video"', sent_xml[-1])

        ring = client.ring_call("bob@example.com", "call-out-99")
        self.assertEqual(ring["action"], "ringing")
        self.assertIn("<ringing", sent_xml[-1])

        acc = client.accept_call("bob@example.com/phone", "call-in-1")
        self.assertTrue(acc["accepted"])
        self.assertIn("<proceed", sent_xml[-1])

        rej = client.reject_call("bob@example.com/phone", "call-in-1", reason="busy")
        self.assertEqual(rej["reason"], "busy")
        self.assertIn("<busy", sent_xml[-1])

        ret = client.retract_call("bob@example.com", "call-out-99")
        self.assertEqual(ret["action"], "retract")
        self.assertIn("<retract", sent_xml[-1])

        term = client.terminate_call("bob@example.com/phone", "call-out-99", reason="success", text="Bye!")
        self.assertTrue(term["terminated"])
        self.assertIn('action="session-terminate"', sent_xml[-1])
        self.assertIn("Bye!", sent_xml[-1])

        polled = client.poll_stanzas()
        self.assertEqual(len(polled["calls"]), 2)
        self.assertEqual(polled["calls"][0]["protocol"], "xep-0353")
        self.assertEqual(polled["calls"][0]["action"], "propose")
        self.assertTrue(polled["calls"][0]["video"])
        self.assertEqual(polled["calls"][1]["protocol"], "xep-0166")
        self.assertEqual(polled["calls"][1]["action"], "session-terminate")
        self.assertEqual(polled["calls"][1]["reason"], "success")

    def test_ice_server_discovery_and_disco_capabilities(self):
        def mock_transport(url, headers, body):
            if "urn:xmpp:extdisco:2" in body:
                return (
                    '<body xmlns="http://jabber.org/protocol/httpbind">'
                    '<iq type="result" xmlns="jabber:client" from="example.com">'
                    '<services xmlns="urn:xmpp:extdisco:2">'
                    '<service type="stun" host="stun.example.com" port="3478" transport="udp"/>'
                    '<service type="turns" host="turn.example.com" port="5349" transport="tcp" username="u1" password="p1"/>'
                    "</services></iq></body>"
                )
            if "disco#info" in body:
                return (
                    '<body xmlns="http://jabber.org/protocol/httpbind">'
                    '<iq type="result" xmlns="jabber:client" from="example.com">'
                    '<query xmlns="http://jabber.org/protocol/disco#info">'
                    '<identity category="server" type="im" name="Prosody"/>'
                    '<feature var="urn:xmpp:jingle:1"/>'
                    '<feature var="urn:xmpp:jingle-message:0"/>'
                    '<feature var="urn:xmpp:jingle:apps:rtp:audio"/>'
                    '<feature var="urn:xmpp:jingle:apps:rtp:video"/>'
                    '<feature var="urn:xmpp:extdisco:2"/>'
                    '<feature var="http://jabber.org/protocol/muc"/>'
                    "</query></iq></body>"
                )
            if "disco#items" in body:
                return (
                    '<body xmlns="http://jabber.org/protocol/httpbind">'
                    '<iq type="result" xmlns="jabber:client" from="example.com">'
                    '<query xmlns="http://jabber.org/protocol/disco#items">'
                    '<item jid="conference.example.com" name="Chatrooms"/>'
                    "</query></iq></body>"
                )
            return '<body xmlns="http://jabber.org/protocol/httpbind"><iq type="result" xmlns="jabber:client"/></body>'

        client = JSXCClient(transport=mock_transport)
        client.attach_session("https://xmpp.example.com/http-bind", "alice@example.com/web", "sid-2", 200)

        ice = client.discover_ice_servers()
        self.assertTrue(ice["has_stun"])
        self.assertTrue(ice["has_turn"])
        self.assertEqual(ice["ice_servers"][0]["urls"], "stun:stun.example.com:3478")
        self.assertEqual(ice["ice_servers"][1]["urls"], "turns:turn.example.com:5349?transport=tcp")
        self.assertEqual(ice["ice_servers"][1]["username"], "u1")
        self.assertEqual(ice["ice_servers"][1]["credential"], "p1")

        disco = client.discover_services()
        self.assertTrue(disco["capabilities"]["jingle"])
        self.assertTrue(disco["capabilities"]["jingle_message_initiation"])
        self.assertTrue(disco["capabilities"]["jingle_rtp_video"])
        self.assertTrue(disco["capabilities"]["external_ice_discovery"])
        self.assertEqual(disco["items"][0]["jid"], "conference.example.com")

    def test_presence_remove_contact_and_dispatcher(self):
        sent_xml = []

        def mock_transport(url, headers, body):
            sent_xml.append(body)
            return '<body xmlns="http://jabber.org/protocol/httpbind"><iq type="result" xmlns="jabber:client"/></body>'

        client = JSXCClient(transport=mock_transport)
        pres = dispatch_jsxc_tool(
            "jsxc_presence",
            {
                "action": "set",
                "show": "dnd",
                "status": "On a call",
                "bosh_url": "https://xmpp.example.com/http-bind",
                "jid": "alice@example.com/web",
                "sid": "sid-disp",
                "rid": 700,
            },
            client=client,
        )
        self.assertEqual(pres["show"], "dnd")
        self.assertEqual(pres["status"], "On a call")
        self.assertEqual(pres["session"]["rid"], 701)

        rem = dispatch_jsxc_tool(
            "jsxc_roster",
            {
                "action": "remove",
                "contact_jid": "spam@example.com",
                "jid": "alice@example.com/web",
            },
            client=client,
        )
        self.assertEqual(rem["removed"], "spam@example.com")
        self.assertIn('subscription="remove"', sent_xml[-1])

        call_res = dispatch_jsxc_tool(
            "jsxc_call",
            {
                "action": "propose",
                "to_jid": "bob@example.com",
                "audio": True,
                "video": False,
                "jid": "alice@example.com/web",
            },
            client=client,
        )
        self.assertEqual(call_res["action"], "propose")
        self.assertEqual(call_res["media"], ["audio"])
        self.assertEqual(call_res["session"]["rid"], 703)


if __name__ == "__main__":
    unittest.main()

import io,json,unittest
from metrics_collector import Collector,validate,BRANCHES,ERROR_CODES,google_client_id
class CollectorTests(unittest.TestCase):
 def setUp(self):self.sent=[];self.server=Collector({'sender-linux':{'measurement_id':'G-TEST','api_secret':'private'}},lambda c,d:self.sent.append((c,d)),clock=lambda:60)
 def request(self,data):
  raw=json.dumps(data).encode();status=[]
  self.server({'REQUEST_METHOD':'POST','CONTENT_LENGTH':str(len(raw)),'wsgi.input':io.BytesIO(raw),'REMOTE_ADDR':'192.0.2.1'},lambda s,h:status.append(s));return status[0]
 def payload(self):return {'branch':'sender-linux','id':'a'*32,'event':'connected'}
 def test_exact_allowlist_and_branch_route(self):
  self.assertEqual(self.request(self.payload()),'204 No Content');self.assertEqual(len(self.sent),1)
  for extra in ('password','text','clipboard','host','token','exception'):
   self.assertEqual(self.request({**self.payload(),extra:'SECRET'}),'400 Bad Request')
  self.assertEqual(len(self.sent),1)
 def test_coded_error_only(self):
  self.assertEqual(self.request({**self.payload(),'event':'coded_failure','code':'GK-NET-1001'}),'204 No Content')
  self.assertEqual(self.request({**self.payload(),'event':'coded_failure','code':'raw secret'}),'400 Bad Request')
 def test_rate_limit_and_no_persistent_ip(self):
  for i in range(20):self.assertEqual(self.request(self.payload()),'204 No Content')
  self.assertEqual(self.request(self.payload()),'429 Too Many Requests')
  self.assertTrue(all(isinstance(k,bytes) for k in self.server.counts))
 def test_upstream_failure_dropped_without_retry(self):
  calls=[]
  def fail(c,d):calls.append(1);raise TimeoutError()
  self.server.send=fail
  self.assertEqual(self.request(self.payload()),'204 No Content');self.assertEqual(len(calls),1)
class RoutingAndBoundsTests(unittest.TestCase):
 def test_each_branch_uses_its_own_stream(self):
  routes={branch:{'measurement_id':'G-TEST'+str(i),'api_secret':'fixture-only'} for i,branch in enumerate(sorted(BRANCHES))}
  sent=[];server=Collector(routes,lambda cfg,data:sent.append((cfg,data)),clock=lambda:60)
  for i,branch in enumerate(sorted(BRANCHES)):
   data={'branch':branch,'id':format(i,'032x'),'event':'app_open'};raw=json.dumps(data).encode();status=[]
   server({'REQUEST_METHOD':'POST','CONTENT_LENGTH':str(len(raw)),'wsgi.input':io.BytesIO(raw),'REMOTE_ADDR':'192.0.2.1'},lambda s,h:status.append(s))
   self.assertEqual(status,['204 No Content'])
   self.assertEqual(sent[-1][0],routes[branch]);self.assertEqual(sent[-1][1]['branch'],branch)
  self.assertEqual(len(sent),10)
 def test_only_documented_failure_codes_are_accepted(self):
  base={'branch':'sender-linux','id':'a'*32,'event':'coded_failure'}
  for code in ERROR_CODES:self.assertEqual(validate({**base,'code':code})['code'],code)
  for code in ('GK-SECRET-1234','GK-NET-9999','GK-'+('A'*200)+'-1001'):
   with self.assertRaises(ValueError):validate({**base,'code':code})
 def test_request_bounds_and_methods(self):
  server=Collector({},lambda c,d:self.fail('Invalid request sent upstream'))
  for method,size in [('GET',1),('POST',0),('POST',1025),('POST',-1)]:
   status=[];server({'REQUEST_METHOD':method,'CONTENT_LENGTH':str(size),'wsgi.input':io.BytesIO(b'{}')},lambda s,h:status.append(s))
   self.assertEqual(status,['400 Bad Request'])

class GoogleIdentityFormatTests(unittest.TestCase):
 def test_positive_numeric_pair_is_stable_and_rotates_with_consent_id(self):
  self.assertEqual(google_client_id('a'*32),'1000601077.999448615')
  self.assertRegex(google_client_id('0'*32),r'^[1-9][0-9]*\.[1-9][0-9]*$')
  self.assertNotEqual(google_client_id('a'*32),google_client_id('b'*32))
  self.assertNotEqual(google_client_id('0'*32),google_client_id('0'*31+'1'))
 def test_non_anonymous_inputs_are_rejected(self):
  for value in ('name@example.com','cookie.123','f'*33,None):
   with self.assertRaises(ValueError):google_client_id(value)

if __name__=='__main__':unittest.main()

import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import collect

class MiniMaxTest(unittest.TestCase):
 def test_utf8_headers_after_long_html_prefix(self):
  page='<html lang="zh-Hans"><head><!--'+'x'*400+'--><meta charset="utf-8"></head>'
  page+='''<body><table>
   <tr><th>模型</th><th>输入价格</th><th>输出价格</th><th>缓存读取</th></tr>
   <tr><td>MiniMax-M4</td><td>5.00</td><td>20.00</td><td>0.30</td></tr>
   <tr><td>MiniMax-M5</td><td>5 10</td><td>20</td><td>0.30</td></tr>
  </table></body></html>'''
  row,=collect.minimax(page.encode())
  self.assertEqual((row['model'],row['currency'],row['input'],row['output'],row['cache_read']),
                   ('MiniMax-M4','CNY',5,20,.3))

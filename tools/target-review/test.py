from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(headless=True)
    p=b.new_page()
    p.goto(Path(__file__).with_name('TargetReview.html').resolve().as_uri())
    assert p.locator('.cards b').all_text_contents()==['₹83.00','2','₹41.50','1']
    p.check('#only')
    assert p.locator('tbody tr').count()==1
    p.fill('#limit','20')
    assert p.locator('tbody tr').count()==2
    p.uncheck('#only')
    head='Keyword,Target match type,Clicks,Total cost (INR),Purchases\n'
    for line,want in [('"a,b",Exact,2,20,0','1 rows'),('x,Exact,2,3,','invalid'),('x,Exact,2,3,1\nx,Exact,1,1,0','Repeated'),('a,Exact,1,-1,0','invalid')]:
        p.evaluate("t=>load(t,'test')",head+line)
        assert want in p.inner_text('#msg')
    print('Demo, filter, threshold, quotes, blanks, repeated and negative checks passed')
    import sys
    for file in sys.argv[1:]:
        p.set_input_files('#file',file)
        p.wait_for_function('f=>document.querySelector("#msg").textContent.includes(f)',arg=Path(file).name,timeout=2000)
        print(p.inner_text('#msg'),p.locator('.cards b').all_text_contents())
    b.close()

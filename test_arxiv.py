import urllib.request
import xml.etree.ElementTree as ET

def test_arxiv():
    query = "AI machine learning"
    url = f"http://export.arxiv.org/api/query?search_query=all:{query.replace(' ', '+')}&start=0&max_results=3"
    try:
        with urllib.request.urlopen(url) as response:
            xml_data = response.read()
            root = ET.fromstring(xml_data)
            
            # ArXiv uses Atom namespace
            namespace = {'atom': 'http://www.w3.org/2005/Atom'}
            entries = root.findall('atom:entry', namespace)
            
            for entry in entries:
                title = entry.find('atom:title', namespace).text
                summary = entry.find('atom:summary', namespace).text
                link = entry.find('atom:id', namespace).text
                print(f"Title: {title.strip()}\nLink: {link}\n")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_arxiv()

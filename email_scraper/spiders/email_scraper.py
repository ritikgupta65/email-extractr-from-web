import scrapy
import re
from scrapy.linkextractors import LinkExtractor
from scrapy.spiders import Spider
from urllib.parse import urlparse

class EmailSpider(Spider):
    name = 'email_spider'

    custom_settings = {
        'DEPTH_LIMIT': 3,  # Limit crawl depth to avoid infinite crawling
        'DOWNLOAD_DELAY': 0.5,  # Be polite to servers
        'ROBOTSTXT_OBEY': True,
    }

    def __init__(self, start_url=None, domain=None, *args, **kwargs):
        super(EmailSpider, self).__init__(*args, **kwargs)
        self.start_urls = [start_url]
        self.allowed_domains = [domain or urlparse(start_url).netloc]
        self.emails_found = set()
        self.link_extractor = LinkExtractor(allow_domains=self.allowed_domains)

    def parse(self, response):
        # 1. Extract emails from raw HTML
        self.emails_found.update(re.findall(r'[\w\.-]+@[\w\.-]+\.\w+', response.text))

        # 2. Extract emails from visible text
        text = ' '.join(response.xpath('//text()').getall())
        self.emails_found.update(re.findall(r'[\w\.-]+@[\w\.-]+\.\w+', text))

        # 3. Extract emails from mailto: links
        mailtos = response.xpath('//a[starts-with(@href, "mailto:")]/@href').getall()
        for mailto in mailtos:
            email = mailto.replace('mailto:', '').split('?')[0]
            if re.match(r'[\w\.-]+@[\w\.-]+\.\w+', email):
                self.emails_found.add(email)

        # 4. Follow all internal links
        links = self.link_extractor.extract_links(response)
        for link in links:
            yield scrapy.Request(url=link.url, callback=self.parse)

    def closed(self, reason):
        with open('emails.json', 'w') as f:
            import json
            json.dump({'emails': list(self.emails_found)}, f, indent=4)
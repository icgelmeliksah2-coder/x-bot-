import logging
import os
import database as db
from news_engine import NewsEngine

# Log yapılandırması
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("test_v2")

def test_news_v2():
    logger.info("--- News Engine V2 Testi Başıyor ---")
    
    # 1. Database Init Check
    db.init_db()
    logger.info("Database başlatıldı.")
    
    # 2. NewsEngine Fetch Test
    engine = NewsEngine()
    news = engine.fetch_latest_news()
    
    if not news:
        logger.error("Haber çekilemedi!")
        return
        
    logger.info(f"Toplam {len(news)} haber çekildi.")
    
    # Görsel olan bir haber ara
    with_img = [n for n in news if n.get("image")]
    logger.info(f"Görseli olan haber sayısı: {len(with_img)}")
    
    for i, item in enumerate(news[:3]):
        logger.info(f"Haber {i+1}: {item['title']} | Kaynak: {item['source']}")
        if item.get("image"):
            logger.info(f"  Görsel: {item['image'][:50]}...")
            
    # 3. Persistence Test
    sample = news[0]
    logger.info(f"Persist testi: {sample['title']}")
    engine.mark_as_seen(sample['title'], sample['link'])
    
    is_shared = db.is_news_shared(sample['title'])
    logger.info(f"Haber DB'ye kaydedildi mi: {is_shared}")
    
    # Tekrar çekildiğinde listede olmamalı
    news_after = engine.fetch_latest_news()
    found = any(n['title'] == sample['title'] for n in news_after)
    if not found:
        logger.info("Persistence başarili: Paylaşilan haber tekrar gelmedi.")
    else:
        logger.error("Persistence başarisiz: Paylaşilan haber hala listede!")

if __name__ == "__main__":
    test_news_v2()

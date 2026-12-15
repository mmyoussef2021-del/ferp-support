# -*- coding: utf-8 -*-
SEC_AR={'pos':'الكاشير والمبيعات والرقابة','inventory':'المخزون والمشتريات','accounting':'الحسابات','callcenter':'الكول سنتر والأوردر أونلاين','hr':'الموارد البشرية','costing':'التكلفة والتسعير'}

MODS={
'ar':[('01','نقاط البيع','pos','الكاشير والمبيعات والرقابة','واجهة الكاشير: تستقبل الطلب، تحسب التكلفة والخصم، تبعته للمطبخ، وتقفل اليوم — وكل ده بيترحّل تلقائيًا على المحاسبي.'),
      ('02','المخزون والمشتريات','inventory','المخزون والمشتريات','أصناف ومخازن، تحويلات بين الفروع، تصنيع، جرد وتسويات، وإشعارات حد الطلب — مربوط بفواتير الشراء.'),
      ('03','الحسابات','accounting','الحسابات','دليل محاسبي، سندات قبض وصرف، قيود يومية، إقفال يومي وتقارير مالية من العمليات اللي بتتم في النظام.'),
      ('04','الكول سنتر والأوردر أونلاين','callcenter','الكول سنتر والأوردر أونلاين','استقبال طلبات التليفون والأوردر أونلاين، تسجيل العميل والعنوان، وربطها بالمطبخ والتوصيل.'),
      ('05','الموارد البشرية','hr','الموارد البشرية','بيانات الموظفين، دوام وحضور بالبصمة، إجازات وسلف، واحتساب الرواتب وقيودها.'),
      ('06','التكلفة والتسعير والتقارير','reports','التكلفة والتسعير','تكلفة الوجبة من وصفتها، هامش الربح، عروض وخصومات، وتقارير التكلفة والربحية لكل صنف.')],
'en':[('01','Point of sale','pos','الكاشير والمبيعات والرقابة','The cashier screen: takes the order, calculates cost and discount, sends it to the kitchen and closes the day — all posted to accounting automatically.'),
      ('02','Inventory & purchasing','inventory','المخزون والمشتريات','Items and warehouses, transfers between branches, manufacturing, stocktakes and adjustments, and reorder alerts — tied to purchase invoices.'),
      ('03','Accounting','accounting','الحسابات','Chart of accounts, receipts and payments, journal entries, daily closing and financial reports built from the operations done in the system.'),
      ('04','Human resources','hr','الموارد البشرية','Employee records, shifts and fingerprint attendance, leaves and advances, payroll and its entries.'),
      ('05','Costing, pricing & reports','reports','التكلفة والتسعير','Meal cost from its recipe, profit margin, offers and discounts, and cost and profitability reports for every item.')],
'fr':[('01','Point de vente','pos','الكاشير والمبيعات والرقابة','L’écran de caisse : prend la commande, calcule le coût et la remise, l’envoie en cuisine et clôture la journée — tout est comptabilisé automatiquement.'),
      ('02','Stocks et achats','inventory','المخزون والمشتريات','Articles et magasins, transferts entre succursales, fabrication, inventaires et ajustements, alertes de réapprovisionnement — liés aux factures d’achat.'),
      ('03','Comptabilité','accounting','الحسابات','Plan comptable, reçus et paiements, écritures, clôture journalière et rapports financiers issus des opérations du système.'),
      ('04','Ressources humaines','hr','الموارد البشرية','Dossiers employés, horaires et pointage par empreinte, congés et avances, calcul de la paie et ses écritures.'),
      ('05','Coûts, tarification et rapports','reports','التكلفة والتسعير','Coût du plat à partir de sa recette, marge, offres et remises, rapports de coût et de rentabilité par article.')],
'tr':[('01','Satış noktası','pos','الكاشير والمبيعات والرقابة','Kasa ekranı: siparişi alır, maliyet ve indirimi hesaplar, mutfağa gönderir ve günü kapatır — hepsi muhasebeye otomatik işlenir.'),
      ('02','Stok ve satın alma','inventory','المخزون والمشتريات','Ürünler ve depolar, şubeler arası transfer, üretim, sayım ve düzeltmeler, minimum sipariş uyarıları — satın alma faturalarına bağlı.'),
      ('03','Muhasebe','accounting','الحسابات','Hesap planı, tahsilat ve ödeme fişleri, yevmiye kayıtları, günlük kapanış ve sistemdeki işlemlerden üretilen mali raporlar.'),
      ('04','İnsan kaynakları','hr','الموارد البشرية','Personel kayıtları, vardiya ve parmak izi devam, izinler ve avanslar, bordro ve kayıtları.'),
      ('05','Maliyet, fiyatlandırma ve raporlar','reports','التكلفة والتسعير','Reçeteden yemek maliyeti, kâr marjı, kampanyalar ve indirimler, her ürün için maliyet ve kârlılık raporları.')],
}

LEADS={
'ar':{'pos':'نقاط البيع هي واجهة الكاشير في فيرب: بتستقبل الطلب، تحسب التكلفة والخصم، تبعته للمطبخ، وتقفل اليوم — وكل ده بيترحّل تلقائيًا على المحاسبي. وبتشتغل أوفلاين لو النت قطع، وتزامن لما يرجع.',
 'inventory':'المخزون في فيرب ماشي مع المشتريات: فاتورة الشراء بتدخل الكمية والتكلفة، والتحويلات بين الفروع بتفضل متسجلة، والجرد والتسويات بتضبط الأرصدة، وإشعارات حد الطلب بتنبّه قبل ما الصنف يخلص.',
 'accounting':'الحسابات هي اللي بتستقبل كل حركة في النظام: دليل حسابات، سندات قبض وصرف، قيود يومية، وإقفال يومي — وتقارير مالية بتتقرأ من نفس العمليات اللي حصلت على الكاشير والمخزن.',
 'callcenter':'الكول سنتر بيستقبل طلبات التليفون والأوردر أونلاين: يسجّل العميل والعنوان والطلب، ويربطه بالمطبخ والتوصيل، ويتابع حالة كل أوردر لحد التسليم.',
 'hr':'الموارد البشرية في فيرب: بيانات الموظفين، دوام وحضور بالبصمة، إجازات وسلف، واحتساب الرواتب وقيودها في المحاسبي.',
 'reports':'التكلفة والتسعير: تكلفة كل وجبة من وصفتها، هامش الربح لكل صنف، العروض والخصومات، وتقارير الربحية — عشان تعرف تكسب كام من كل طبق فعلًا.'},
'en':{'pos':'Point of sale is the cashier front end: it takes the order, calculates cost and discount, sends it to the kitchen and closes the day — all posted to accounting automatically. It keeps working offline when the connection drops and syncs when it returns.',
 'inventory':'Inventory in FERP runs with purchasing: the purchase invoice brings in the quantity and cost, transfers between branches stay recorded, stocktakes and adjustments correct the balances, and reorder alerts warn you before an item runs out.',
 'accounting':'Accounting receives every movement in the system: chart of accounts, receipts and payments, journal entries and the daily closing — with financial reports read from the same operations done at the cashier and the warehouse.',
 'hr':'Human resources in FERP: employee records, shifts and fingerprint attendance, leaves and advances, payroll and its accounting entries.',
 'reports':'Costing and pricing: the cost of every meal from its recipe, the profit margin per item, offers and discounts, and profitability reports — so you know what each dish really earns.'},
'fr':{'pos':'Le point de vente est l’interface de caisse : il prend la commande, calcule le coût et la remise, l’envoie en cuisine et clôture la journée — tout est comptabilisé automatiquement. Il continue de fonctionner hors ligne et se synchronise au retour du réseau.',
 'inventory':'Les stocks fonctionnent avec les achats : la facture d’achat apporte la quantité et le coût, les transferts entre succursales restent enregistrés, les inventaires et ajustements corrigent les soldes, et les alertes de réapprovisionnement préviennent avant la rupture.',
 'accounting':'La comptabilité reçoit chaque mouvement du système : plan comptable, reçus et paiements, écritures et clôture journalière — avec des rapports financiers issus des mêmes opérations faites en caisse et au magasin.',
 'hr':'Les ressources humaines dans FERP : dossiers employés, horaires et pointage par empreinte, congés et avances, calcul de la paie et ses écritures comptables.',
 'reports':'Coûts et tarification : le coût de chaque plat à partir de sa recette, la marge par article, les offres et remises, et les rapports de rentabilité — pour savoir ce que chaque plat rapporte vraiment.'},
'tr':{'pos':'Satış noktası kasa arayüzüdür: siparişi alır, maliyet ve indirimi hesaplar, mutfağa gönderir ve günü kapatır — hepsi muhasebeye otomatik işlenir. Bağlantı kesilse de çevrimdışı çalışır ve geri geldiğinde senkronize olur.',
 'inventory':'FERP’te stok satın alma ile birlikte yürür: satın alma faturası miktarı ve maliyeti getirir, şubeler arası transferler kayıtlı kalır, sayım ve düzeltmeler bakiyeleri düzeltir, minimum sipariş uyarıları ürün bitmeden haber verir.',
 'accounting':'Muhasebe sistemdeki her hareketi alır: hesap planı, tahsilat ve ödeme fişleri, yevmiye kayıtları ve günlük kapanış — mali raporlar kasadaki ve depodaki aynı işlemlerden okunur.',
 'hr':'FERP’te insan kaynakları: personel kayıtları, vardiya ve parmak izi devam, izinler ve avanslar, bordro ve muhasebe kayıtları.',
 'reports':'Maliyet ve fiyatlandırma: her yemeğin reçetesinden maliyeti, ürün başına kâr marjı, kampanyalar ve indirimler, kârlılık raporları — her tabağın gerçekte ne kazandırdığını bilmek için.'},
}

STATS={'ar':[('{n}','فيديو شرح'),('{s}','أقسام'),('4','لغات'),('3','دول')],
 'en':[('{n}','explainer videos'),('{s}','system areas'),('4','languages'),('3','countries')],
 'fr':[('{n}','vidéos explicatives'),('{s}','domaines'),('4','langues'),('3','pays')],
 'tr':[('{n}','anlatım videosu'),('{s}','sistem alanı'),('4','dil'),('3','ülke')]}
PROOF={'ar':[('1993','بداية الشركة'),('48','نظامًا'),('29','دولة'),('6','لغات')],
 'en':[('1993','company founded'),('48','systems'),('29','countries'),('6','languages')],
 'fr':[('1993','création'),('48','systèmes'),('29','pays'),('6','langues')],
 'tr':[('1993','kuruluş'),('48','sistem'),('29','ülke'),('6','dil')]}

FAQ={'ar':[('إزاي أعمل تحويل مخزني باستلام يدوي؟','من شاشة «تحويل مخزني»: املأ الفرع والتاريخ ونوع التحويل واحفظ — يُخصم من المصدر ويُسجَّل قيد في حساب وسيط، وبعدها سجّل «استلام المخزن» بالكمية الفعلية فيُضاف للوجهة ويُقفل الوسيط على صفر.'),
 ('إيه الفرق بين الاستلام الآلي واليدوي؟','الآلي بيستلم الكمية كاملة بمجرد التحويل، واليدوي بيستنى تسجيل الاستلام بالكمية الفعلية — أنسب لو فيه فرق تحميل أو تلف.'),
 ('إزاي أسجل فرق الجرد في تسوية مخزنية؟','قائمة الجرد بتطلع الفرق بين المسجل والفعلي، والتسوية بتسجل الفرق ويترحّل قيده تلقائيًا على حساب الفروق.'),
 ('إيه هو تقرير الإقفال اليومي؟','ملخص آخر اليوم: مبيعات، تحصيل، مصروفات، وفرق الكاشير — بيتقفل قبل ما الفرع يقفل.'),
 ('إزاي أضيف مستخدم وأحدد صلاحياته؟','من شاشة المستخدمين: تضيف المستخدم وتحدد صلاحياته على الشاشات والفروع، وكل حركة بتتسجل باسمه.')],
'en':[('How do I make a stock transfer with manual receipt?','From the Stock Transfer screen: fill in the branch, the date and the transfer type and save — the quantity leaves the source and an entry is posted to an intermediate account. Then record the warehouse receipt with the actual quantity: it is added to the destination and the intermediate account closes to zero.'),
 ('What is the difference between automatic and manual receipt?','Automatic receives the full quantity as soon as the transfer is saved; manual waits for the receipt to be recorded with the actual quantity, which suits load differences or damage.'),
 ('How do I record a stocktake difference?','The stocktake list shows the difference between the recorded and the actual quantity; the adjustment records it and its entry is posted automatically to the difference account.'),
 ('What is the daily closing report?','An end-of-day summary: sales, collections, expenses and the cashier difference — closed before the branch closes.'),
 ('How do I add a user and set permissions?','From the Users screen: add the user and set permissions per screen and branch; every action is logged under their name.')],
'fr':[('Comment faire un transfert de stock avec réception manuelle ?','Depuis l’écran « Transfert de stock » : renseignez la succursale, la date et le type de transfert puis enregistrez — la quantité sort de la source et une écriture est passée sur un compte intermédiaire. Enregistrez ensuite la réception magasin avec la quantité réelle : elle est ajoutée à la destination et le compte intermédiaire est soldé.'),
 ('Quelle différence entre réception automatique et manuelle ?','L’automatique réceptionne toute la quantité dès l’enregistrement du transfert ; la manuelle attend la réception avec la quantité réelle, ce qui convient aux écarts de chargement ou aux avaries.'),
 ('Comment enregistrer un écart d’inventaire ?','La liste d’inventaire affiche l’écart entre le stocké et le réel ; l’ajustement l’enregistre et son écriture est passée automatiquement sur le compte d’écart.'),
 ('Qu’est-ce que le rapport de clôture journalière ?','Un résumé de fin de journée : ventes, encaissements, dépenses et écart de caisse — clôturé avant la fermeture de la succursale.'),
 ('Comment ajouter un utilisateur et ses droits ?','Depuis l’écran Utilisateurs : ajoutez l’utilisateur et définissez ses droits par écran et par succursale ; chaque action est enregistrée sous son nom.')],
'tr':[('Manuel teslim ile stok transferi nasıl yapılır?','«Stok Transferi» ekranından: şubeyi, tarihi ve transfer tipini doldurup kaydedin — miktar kaynaktan düşer ve ara hesaba kayıt atılır. Ardından gerçek miktarla depo teslimini kaydedin: hedefe eklenir ve ara hesap sıfıra kapanır.'),
 ('Otomatik ve manuel teslim arasındaki fark nedir?','Otomatik, transfer kaydedilir kaydedilmez tüm miktarı teslim alır; manuel, teslimin gerçek miktarla kaydedilmesini bekler — yükleme farkı veya hasar varsa daha uygundur.'),
 ('Sayım farkı nasıl kaydedilir?','Sayım listesi kayıtlı ve gerçek miktar arasındaki farkı gösterir; düzeltme farkı kaydeder ve kaydı otomatik olarak fark hesabına işlenir.'),
 ('Günlük kapanış raporu nedir?','Gün sonu özeti: satış, tahsilat, giderler ve kasa farkı — şube kapanmadan önce kapatılır.'),
 ('Kullanıcı ekleyip yetkilerini nasıl belirlerim?','Kullanıcılar ekranından: kullanıcıyı ekleyin ve ekran ile şube bazında yetkilerini belirleyin; her işlem onun adına kaydedilir.')]}

BRANCHES={'ar':[('🇱🇾 ليبيا','الحلول النهائية — طرابلس',[('العنوان','طرابلس — جنزور، الطريق الدائري'),('الهاتف','+218 93-0240643'),('البريد','info@ultimate-ly.com'),('الموقع','ultimate-ly.com')]),
 ('🇪🇬 مصر','الحلول النهائية — الدقي',[('العنوان','10 شارع محيي الدين أبو العز، الدقي'),('الهاتف','02-37489333'),('موبايل','0101 686 6630 · 0101 686 6628'),('البريد','marketing@ultimate-eg.net')])],
'en':[('🇱🇾 Libya','Ultimate Solutions — Tripoli',[('Address','Tripoli — Janzur, ring road'),('Phone','+218 93-0240643'),('Email','info@ultimate-ly.com'),('Website','ultimate-ly.com')]),
 ('🇪🇬 Egypt','Ultimate Solutions — Dokki',[('Address','10 Mohy El-Din Abu El-Ezz St., Dokki'),('Phone','02-37489333'),('Mobile','0101 686 6630 · 0101 686 6628'),('Email','marketing@ultimate-eg.net')])],
'fr':[('🇱🇾 Libye','Ultimate Solutions — Tripoli',[('Adresse','Tripoli — Janzour, route de contournement'),('Téléphone','+218 93-0240643'),('E-mail','info@ultimate-ly.com'),('Site','ultimate-ly.com')]),
 ('🇪🇬 Égypte','Ultimate Solutions — Dokki',[('Adresse','10 rue Mohy El-Din Abu El-Ezz, Dokki'),('Téléphone','02-37489333'),('Mobile','0101 686 6630 · 0101 686 6628'),('E-mail','marketing@ultimate-eg.net')])],
'tr':[('🇱🇾 Libya','Ultimate Solutions — Trablus',[('Adres','Trablus — Janzur, çevre yolu'),('Telefon','+218 93-0240643'),('E-posta','info@ultimate-ly.com'),('Web','ultimate-ly.com')]),
 ('🇪🇬 Mısır','Ultimate Solutions — Dokki',[('Adres','10 Mohy El-Din Abu El-Ezz Cad., Dokki'),('Telefon','02-37489333'),('Mobil','0101 686 6630 · 0101 686 6628'),('E-posta','marketing@ultimate-eg.net')])]}

COMPANY={'ar':('فيرب من تطوير مجموعة الحلول النهائية','الأنظمة المتخصصة في أنظمة ERP منذ عام 1993، ولديها 48 نظامًا و29 دولة وبست لغات. فروع المجموعة في ليبيا ومصر والسعودية.'),
 'en':('FERP is built by Ultimate Solutions Group','Specialists in ERP systems since 1993, with 48 systems across 29 countries and six languages. Group branches in Libya, Egypt and Saudi Arabia.'),
 'fr':('FERP est développé par Ultimate Solutions Group','Spécialiste des systèmes ERP depuis 1993, avec 48 systèmes dans 29 pays et six langues. Succursales en Libye, en Égypte et en Arabie saoudite.'),
 'tr':('FERP, Ultimate Solutions Group tarafından geliştirilmiştir','1993’ten beri ERP sistemlerinde uzman; 29 ülkede 48 sistem ve altı dil. Grup şubeleri Libya, Mısır ve Suudi Arabistan’da.')}

SUPPORT={'ar':[('واتساب','+20 102 992 7423'),('هاتف','+20 102 992 7423'),('بريد','ferp@ultimate-eg.net')],
 'en':[('WhatsApp','+20 102 992 7423'),('Phone','+20 102 992 7423'),('Email','ferp@ultimate-eg.net')],
 'fr':[('WhatsApp','+20 102 992 7423'),('Téléphone','+20 102 992 7423'),('E-mail','ferp@ultimate-eg.net')],
 'tr':[('WhatsApp','+20 102 992 7423'),('Telefon','+20 102 992 7423'),('E-posta','ferp@ultimate-eg.net')]}
TAWK='https://tawk.to/chat/6061c9a5067c2605c0bd4bcf/1f1uvncno'
WA='https://wa.me/201029927423'

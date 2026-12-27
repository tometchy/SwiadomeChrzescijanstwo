---
title: Fundacja Świadome Chrześcijaństwo
permalink: /fundacja/
---

Informujemy naszych czytelników że przeszliśmy kolejne przekształcenie i ze Stowarzyszenia Świadome Chrześcijaństwo staliśmy się Fundacją. W związku z powyższym na stanie magazynowym mamy pozycje wydane przez stowarzyszenie fundacje i inne podmioty gospodarcze. Prosimy więc by w tytule przelewu wpisywać podany przez nas, podczas realizacji zamówienia konkretny wpis lub: NA CELE STATUTOWE.

Dla tych, którzy chcą uregulować swoje zaległe opłaty za gazetki, jak również tym którzy żyjąc Bożym życiem, a nie teorią, chcą wspierać wspólnie z nami dzieło tłumaczenia i wydawania Duchowej literatury dla naszego kraju, podajemy numer konta.

Fundacja Świadome Chrześcijaństwo
Nr rachunku: 51175000120000000034138044

Pytania dotyczące wydawnictwa / zamówień proszę kierować na adres brata@o2.pl ( brata@o2.pl).

{% if site.data.fundacja_dokumenty %}{% for doc in site.data.fundacja_dokumenty %}
- [{{ doc.title }}]({% if doc.local %}{{ doc.url | relative_url | uri_escape }}{% else %}{{ doc.url }}{% endif %})
{% endfor %}{% endif %}

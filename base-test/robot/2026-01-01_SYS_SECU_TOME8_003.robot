*** Settings ***
Documentation	Fiche Robot du test SYS_SECU_TOME8_003.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	100 ms
${exigences_cas_3}	SSS_TOME8_REQ_039 SSS_TOME8_REQ_073 SSS_TOME8_REQ_046 SSS_TOME8_REQ_092

*** Test Cases ***
Lancer le scénario nominal 1
	Documentation	@requirements: SSS_TOME8_REQ_061 SSS_TOME8_REQ_075 SSS_TOME8_REQ_100 SSS_TOME8_REQ_019
	Provoquer le cas dégradé
	Contrôler les journaux

Lancer le scénario nominal 2
	Documentation	@requirements: SSS_TOME8_REQ_082 SSS_TOME8_REQ_092 SSS_TOME8_REQ_059 SSS_TOME8_REQ_123 SSS_TOME8_REQ_116 SSS_TOME8_REQ_039
	Couper puis rétablir la liaison

Rejouer la séquence opérateur 3
	Documentation	@requirements: ${exigences_cas_3}
	Lancer le scénario nominal	${DELAI}
	Contrôler les journaux	${DELAI}

Rejouer la séquence opérateur 4
	Documentation	@author: P. Durand
	...	@writingStatus: validé
	...	@comment: repris de la campagne V1
	...	@requirements: SSS_TOME8_REQ_116 SSS_TOME8_REQ_058 SSS_TOME8_REQ_123
	Rejouer la séquence opérateur

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal

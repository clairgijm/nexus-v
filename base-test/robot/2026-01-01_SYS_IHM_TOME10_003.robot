*** Settings ***
Documentation	@title: Fiche Robot du test SYS_IHM_TOME10_003
...	@author: C. Bernard
...	@writingStatus: brouillon
...	@requirements: SSS_TOME10_REQ_076, SSS_TOME10_REQ_045, SSS_TOME10_REQ_073, SSS_TOME10_REQ_085,
...	SSS_TOME10_REQ_088, SSS_TOME10_REQ_096, SSS_TOME10_REQ_095, ${exigences_cas_4},
...	SSS_TOME10_REQ_101, SSS_TOME10_REQ_035, ${exigences_cas_6}
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	100 ms
${exigences_cas_4}	SSS_TOME10_REQ_049
${exigences_cas_5}	SSS_TOME10_REQ_095,SSS_TOME10_REQ_035
${exigences_cas_6}	SSS_TOME10_REQ_016, SSS_TOME10_REQ_035

*** Test Cases ***
Couper puis rétablir la liaison 1
	Rejouer la séquence opérateur	${DELAI}
	Vérifier l'affichage de l'IHM	requirements=SSS_TOME10_REQ_076, SSS_TOME10_REQ_045, SSS_TOME10_REQ_073

Couper puis rétablir la liaison 2
	Rejouer la séquence opérateur	${DELAI}	requirements=SSS_TOME10_REQ_085,SSS_TOME10_REQ_088
	Contrôler les journaux	${DELAI}
	Lancer le scénario nominal

Contrôler les journaux 3
	Contrôler les journaux
	Couper puis rétablir la liaison	requirements=SSS_TOME10_REQ_073, SSS_TOME10_REQ_096, SSS_TOME10_REQ_095

Provoquer le cas dégradé 4
	Vérifier l'affichage de l'IHM	${DELAI}
	...	requirements=${exigences_cas_4},SSS_TOME10_REQ_101	timeout=30

Vérifier l'affichage de l'IHM 5
	Couper puis rétablir la liaison	${DELAI}
	Lancer le scénario nominal	requirements=${exigences_cas_5}
	Provoquer le cas dégradé

Provoquer le cas dégradé 6
	Vérifier l'affichage de l'IHM	${DELAI}	requirements=${exigences_cas_6}	timeout=30

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal

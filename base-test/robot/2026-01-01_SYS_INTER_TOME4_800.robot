*** Settings ***
Documentation	Fiche Robot du test SYS_INTER_TOME4_800.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	100 ms
${exigences_cas_5}	SSS_TOME5_REQ_034, SSS_TOME4_REQ_017

*** Test Cases ***
Provoquer le cas dégradé 1
	Documentation	@author: L. Petit
	...	@writingStatus: brouillon
	...	@requirements: SSS_TOME4_REQ_017 SSS_TOME5_REQ_034
	...	@comment: cas limite
	Couper puis rétablir la liaison	${DELAI}
	Couper puis rétablir la liaison
	Rejouer la séquence opérateur

Rejouer la séquence opérateur 2
	Documentation	@author: J. Martin
	...	@requirements: SSS_TOME5_REQ_021
	...	@writingStatus: en cours
	Contrôler les journaux
	Couper puis rétablir la liaison	${DELAI}

Vérifier l'affichage de l'IHM 3
	Documentation	@author: C. Bernard
	...	@requirements: SSS_TOME5_REQ_082
	...	@writingStatus: relu
	Provoquer le cas dégradé

Contrôler les journaux 4
	Documentation	@requirements: SSS_TOME5_REQ_020
	...	@author: L. Petit
	...	@writingStatus: validé
	Rejouer la séquence opérateur
	Rejouer la séquence opérateur	${DELAI}

Couper puis rétablir la liaison 5
	Documentation	@author: C. Bernard
	...	@writingStatus: en cours
	...	@requirements: ${exigences_cas_5}
	...	@comment: à rejouer après chaque livraison
	Contrôler les journaux
	Provoquer le cas dégradé	${DELAI}

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal

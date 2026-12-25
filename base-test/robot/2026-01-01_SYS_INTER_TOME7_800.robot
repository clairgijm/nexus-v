*** Settings ***
Documentation	Fiche Robot du test SYS_INTER_TOME7_800.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	100 ms
${base_cas_1}	SSS_TOME7_REQ_103
${exigences_cas_1}	${base_cas_1}, SSS_TOME8_REQ_046
${exigences_cas_5}	SSS_TOME8_REQ_046

*** Test Cases ***
Contrôler les journaux 1
	Documentation	@author: C. Bernard
	...	@writingStatus: en cours
	...	@comment: cas limite
	...	@requirements: ${exigences_cas_1}
	Provoquer le cas dégradé
	Couper puis rétablir la liaison
	Lancer le scénario nominal

Provoquer le cas dégradé 2
	Documentation	@requirements: SSS_TOME8_REQ_039
	Vérifier l'affichage de l'IHM
	Provoquer le cas dégradé

Rejouer la séquence opérateur 3
	Documentation	@author: L. Petit
	...	@writingStatus: en cours
	...	@requirements: SSS_TOME7_REQ_073 SSS_TOME8_REQ_039
	Lancer le scénario nominal

Contrôler les journaux 4
	Documentation	@author: C. Bernard
	...	@writingStatus: brouillon
	...	@comment: à rejouer après chaque livraison
	...	@requirements: SSS_TOME8_REQ_058
	Provoquer le cas dégradé	${DELAI}

Provoquer le cas dégradé 5
	Documentation	@requirements: ${exigences_cas_5}
	...	@author: P. Durand
	...	@writingStatus: en cours
	Couper puis rétablir la liaison
	Provoquer le cas dégradé

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal

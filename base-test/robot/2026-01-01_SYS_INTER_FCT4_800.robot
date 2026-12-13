*** Settings ***
Documentation	Fiche Robot du test SYS_INTER_FCT4_800.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	500 ms
${exigences_cas_2}	SSS_FCT5_REQ_050
${exigences_cas_4}	SSS_FCT4_REQ_027

*** Test Cases ***
Couper puis rétablir la liaison 1
	Documentation	@requirements: SSS_FCT5_REQ_046
	Contrôler les journaux
	Lancer le scénario nominal	${DELAI}

Lancer le scénario nominal 2
	Documentation	@requirements: ${exigences_cas_2} SSS_FCT5_REQ_067
	Provoquer le cas dégradé	${DELAI}
	Contrôler les journaux

Rejouer la séquence opérateur 3
	Documentation	@requirements: SSS_FCT5_REQ_067
	...	@author: C. Bernard
	...	@writingStatus: validé
	Couper puis rétablir la liaison

Provoquer le cas dégradé 4
	Documentation	@requirements: ${exigences_cas_4}
	...	@author: L. Petit
	...	@writingStatus: validé
	Provoquer le cas dégradé
	Couper puis rétablir la liaison
	Rejouer la séquence opérateur

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal

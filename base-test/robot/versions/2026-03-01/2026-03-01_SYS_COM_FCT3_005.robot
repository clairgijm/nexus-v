*** Settings ***
Documentation    Fiche Robot du test SYS_COM_FCT3_005.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_2}    SSS_FCT3_REQ_141 SSS_FCT3_REQ_019 SSS_FCT3_REQ_025 SSS_FCT3_REQ_041 SSS_FCT3_REQ_127
${base_cas_3}    SSS_FCT3_REQ_094,SSS_FCT3_REQ_009
${exigences_cas_3}    ${base_cas_3}, SSS_FCT3_REQ_017, SSS_FCT3_REQ_132

*** Test Cases ***
Rejouer la séquence opérateur 1
    Documentation    @requirements: SSS_FCT3_REQ_018 SSS_FCT3_REQ_104 SSS_FCT3_REQ_021 SSS_FCT3_REQ_068 SSS_FCT3_REQ_008
    Lancer le scénario nominal

Lancer le scénario nominal 2
    Documentation    @author: C. Bernard
    ...    @writingStatus: relu
    ...    @requirements: ${exigences_cas_2}
    Contrôler les journaux
    Provoquer le cas dégradé
    Rejouer la séquence opérateur

Lancer le scénario nominal 3
    Documentation    @requirements: ${exigences_cas_3} SSS_FCT3_REQ_018 SSS_FCT3_REQ_059
    Couper puis rétablir la liaison
    Contrôler les journaux
    Contrôler les journaux

Contrôler les journaux 4
    Documentation    @author: M. Moreau
    ...    @writingStatus: en cours
    ...    @requirements: SSS_FCT3_REQ_008 SSS_FCT3_REQ_127 SSS_FCT3_REQ_012 SSS_FCT3_REQ_111 SSS_FCT3_REQ_104 SSS_FCT3_REQ_041
    ...    @comment: repris de la campagne V1
    Contrôler les journaux

Provoquer le cas dégradé 5
    Documentation    @requirements: SSS_FCT3_REQ_101 SSS_FCT3_REQ_082 SSS_FCT3_REQ_059
    ...    @author: P. Durand
    ...    @writingStatus: validé
    ...    @comment: dépend du simulateur
    Contrôler les journaux    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal

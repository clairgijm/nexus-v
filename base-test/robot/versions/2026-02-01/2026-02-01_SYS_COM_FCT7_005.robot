*** Settings ***
Documentation    Fiche Robot du test SYS_COM_FCT7_005.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_1}    SSS_FCT7_REQ_046, SSS_FCT7_REQ_066, SSS_FCT7_REQ_125, SSS_FCT7_REQ_116, SSS_FCT7_REQ_040, SSS_FCT7_REQ_037
${base_cas_4}    SSS_FCT7_REQ_019
${exigences_cas_4}    ${base_cas_4}, SSS_FCT7_REQ_008

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
    Documentation    @author: L. Petit
    ...    @requirements: ${exigences_cas_1}
    ...    @writingStatus: brouillon
    ...    @comment: cas limite
    Vérifier l'affichage de l'IHM

Lancer le scénario nominal 2
    Documentation    @requirements: SSS_FCT7_REQ_050 SSS_FCT7_REQ_025 SSS_FCT7_REQ_120 SSS_FCT7_REQ_037 SSS_FCT7_REQ_125
    ...    @author: P. Durand
    ...    @writingStatus: brouillon
    Rejouer la séquence opérateur

Lancer le scénario nominal 3
    Documentation    @author: L. Petit
    ...    @writingStatus: validé
    ...    @requirements: SSS_FCT7_REQ_129 SSS_FCT7_REQ_040 SSS_FCT7_REQ_036 SSS_FCT7_REQ_071 SSS_FCT7_REQ_116
    ...    @comment: cas limite
    Couper puis rétablir la liaison    ${DELAI}
    Lancer le scénario nominal
    Lancer le scénario nominal

Provoquer le cas dégradé 4
    Documentation    @author: L. Petit
    ...    @writingStatus: en cours
    ...    @requirements: ${exigences_cas_4} SSS_FCT7_REQ_089
    Contrôler les journaux
    Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 5
    Documentation    @requirements: SSS_FCT7_REQ_114 SSS_FCT7_REQ_004 SSS_FCT7_REQ_136 SSS_FCT7_REQ_066
    ...    @author: L. Petit
    ...    @writingStatus: brouillon
    ...    @comment: cas limite
    Rejouer la séquence opérateur
    Lancer le scénario nominal

Rejouer la séquence opérateur 6
    Documentation    @requirements: SSS_FCT7_REQ_054 SSS_FCT7_REQ_047 SSS_FCT7_REQ_061 SSS_FCT7_REQ_046
    ...    @author: M. Moreau
    ...    @writingStatus: en cours
    Lancer le scénario nominal    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal

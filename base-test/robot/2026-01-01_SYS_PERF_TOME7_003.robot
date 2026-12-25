*** Settings ***
Documentation    Fiche Robot du test SYS_PERF_TOME7_003.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_3}    SSS_TOME7_REQ_002 SSS_TOME7_REQ_088

*** Test Cases ***
Couper puis rétablir la liaison 1
    Documentation    @author: J. Martin
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_TOME7_REQ_051 SSS_TOME7_REQ_087 SSS_TOME7_REQ_029 SSS_TOME7_REQ_118 SSS_TOME7_REQ_079
    Provoquer le cas dégradé    ${DELAI}
    Contrôler les journaux

Couper puis rétablir la liaison 2
    Documentation    @author: J. Martin
    ...    @writingStatus: en cours
    ...    @requirements: SSS_TOME7_REQ_017 SSS_TOME7_REQ_104 SSS_TOME7_REQ_079 SSS_TOME7_REQ_028 SSS_TOME7_REQ_029
    Vérifier l'affichage de l'IHM    ${DELAI}
    Provoquer le cas dégradé    ${DELAI}
    Vérifier l'affichage de l'IHM    ${DELAI}

Lancer le scénario nominal 3
    Documentation    @requirements: ${exigences_cas_3} SSS_TOME7_REQ_030 SSS_TOME7_REQ_103 SSS_TOME7_REQ_028 SSS_TOME7_REQ_104
    Lancer le scénario nominal

Contrôler les journaux 4
    Documentation    @requirements: SSS_TOME7_REQ_068 SSS_TOME7_REQ_033 SSS_TOME7_REQ_040
    ...    @author: P. Durand
    ...    @writingStatus: validé
    ...    @comment: cas limite
    Couper puis rétablir la liaison
    Provoquer le cas dégradé    ${DELAI}
    Couper puis rétablir la liaison

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal

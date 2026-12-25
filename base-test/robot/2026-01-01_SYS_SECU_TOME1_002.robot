*** Settings ***
Documentation    Fiche Robot du test SYS_SECU_TOME1_002.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_3}    SSS_TOME1_REQ_117, SSS_TOME1_REQ_064, SSS_TOME1_REQ_135, SSS_TOME1_REQ_071, SSS_TOME1_REQ_127

*** Test Cases ***
Contrôler les journaux 1
    Documentation    @author: C. Bernard
    ...    @requirements: SSS_TOME1_REQ_131 SSS_TOME1_REQ_089 SSS_TOME1_REQ_127 SSS_TOME1_REQ_082 SSS_TOME1_REQ_128 SSS_TOME1_REQ_117
    ...    @writingStatus: en cours
    Provoquer le cas dégradé
    Provoquer le cas dégradé

Contrôler les journaux 2
    Documentation    @requirements: SSS_TOME1_REQ_128 SSS_TOME1_REQ_100 SSS_TOME1_REQ_048 SSS_TOME1_REQ_077 SSS_TOME1_REQ_071
    Lancer le scénario nominal    ${DELAI}
    Vérifier l'affichage de l'IHM
    Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 3
    Documentation    @requirements: ${exigences_cas_3}
    Provoquer le cas dégradé

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal

*** Settings ***
Documentation    @title: Fiche Robot du test SYS_SUP_TOME10_963
...    @author: P. Durand
...    @writingStatus: validé
...    @comment: cas limite
...    @requirements: ${exigences_cas_1}, SSS_TOME10_REQ_006, SSS_TOME10_REQ_082
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_1}    SSS_TOME10_REQ_045

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
    Lancer le scénario nominal    requirements=${exigences_cas_1}

Contrôler les journaux 2
    Couper puis rétablir la liaison    requirements=SSS_TOME10_REQ_006,SSS_TOME10_REQ_082
    Couper puis rétablir la liaison    ${DELAI}

Lancer le scénario nominal 3
    Couper puis rétablir la liaison    requirements=SSS_TOME10_REQ_082
    Contrôler les journaux
    Provoquer le cas dégradé

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal

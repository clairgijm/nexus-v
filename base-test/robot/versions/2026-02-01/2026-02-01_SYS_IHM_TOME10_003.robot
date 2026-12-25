*** Settings ***
Documentation    @title: Fiche Robot du test SYS_IHM_TOME10_003
...    @author: P. Durand
...    @writingStatus: relu
...    @comment: cas limite
...    @requirements: ${exigences_cas_1}, SSS_TOME10_REQ_045, SSS_TOME10_REQ_076, SSS_TOME10_REQ_095,
...    SSS_TOME10_REQ_085, SSS_TOME10_REQ_101, SSS_TOME10_REQ_049, SSS_TOME10_REQ_073,
...    SSS_TOME10_REQ_035, SSS_TOME10_REQ_030, SSS_TOME10_REQ_088, SSS_TOME10_REQ_096,
...    ${exigences_cas_9}
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_1}    SSS_TOME10_REQ_016,SSS_TOME10_REQ_108,SSS_TOME10_REQ_030
${exigences_cas_4}    SSS_TOME10_REQ_073
${exigences_cas_9}    SSS_TOME10_REQ_096

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
    Provoquer le cas dégradé
    Contrôler les journaux
    Vérifier l'affichage de l'IHM    ${DELAI}
    ...    requirements=${exigences_cas_1}

Contrôler les journaux 2
    Couper puis rétablir la liaison    requirements=SSS_TOME10_REQ_045,SSS_TOME10_REQ_076,SSS_TOME10_REQ_095,SSS_TOME10_REQ_085
    Provoquer le cas dégradé
    Lancer le scénario nominal

Provoquer le cas dégradé 3
    Contrôler les journaux
    ...    requirements=SSS_TOME10_REQ_101,SSS_TOME10_REQ_049    retries=3

Provoquer le cas dégradé 4
    Contrôler les journaux    ${DELAI}
    Provoquer le cas dégradé
    Provoquer le cas dégradé    requirements=${exigences_cas_4}

Contrôler les journaux 5
    Contrôler les journaux    requirements=SSS_TOME10_REQ_035
    Contrôler les journaux

Vérifier l'affichage de l'IHM 6
    Provoquer le cas dégradé    requirements=SSS_TOME10_REQ_030

Contrôler les journaux 7
    Vérifier l'affichage de l'IHM    ${DELAI}    requirements=SSS_TOME10_REQ_095

Couper puis rétablir la liaison 8
    Vérifier l'affichage de l'IHM
    Couper puis rétablir la liaison    requirements=SSS_TOME10_REQ_088, SSS_TOME10_REQ_096    mode=nominal

Provoquer le cas dégradé 9
    Vérifier l'affichage de l'IHM
    Lancer le scénario nominal
    ...    requirements=${exigences_cas_9}

Vérifier l'affichage de l'IHM 10
    Lancer le scénario nominal
    Contrôler les journaux
    Vérifier l'affichage de l'IHM    requirements=SSS_TOME10_REQ_085    mode=nominal

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
